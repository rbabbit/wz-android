"""Hide only the native diagnostic console format; retain every engine/logging path.

The diagnostic format is an immutable C string in the WASM data section. A
leading NUL makes snprintf produce an empty console message. No WASM code,
exports, addresses, section lengths, gameplay or data packages are changed.
This also covers Maze's separately retained engine without substituting a
different engine build. Run after a native relink and before packaging.
"""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
FILES=['app/src/main/assets/warzone/warzone2100.wasm',
 'app/src/main/assets/warzone/warzone2100-towers-052.wasm',
 'app/src/main/assets/multiplayer/warzone2100.wasm',
 'warzone-data/src/main/assets/warzone/escort/warzone2100-towers-052.wasm']
FORMAT=b'Error! (Check your logs!): %.78s\0'
QUIET=b'\0'+FORMAT[1:]
def leb(data,pos):
 value=0;shift=0
 while True:
  b=data[pos];pos+=1;value|=(b&127)<<shift
  if not b&128:return value,pos
  shift+=7
  if shift>35:raise ValueError('Invalid WASM section length')
def ensure_quiet_errors(root=ROOT,backup=None):
 rows=[]
 for name in FILES:
  path=root/name;data=path.read_bytes();before=hashlib.sha256(data).hexdigest()
  if data.count(QUIET)==1 and FORMAT not in data:
   rows.append({'path':name,'alreadyQuiet':True,'sha256':before});continue
  if data[:8]!=b'\0asm\x01\0\0\0' or data.count(FORMAT)!=1:raise ValueError('Unknown native diagnostic format: '+name)
  offset=data.index(FORMAT);pos=8;in_data=False
  while pos<len(data):
   kind=data[pos];length,start=leb(data,pos+1);end=start+length
   if end>len(data):raise ValueError('Invalid WASM section')
   if start<=offset and offset+len(FORMAT)<=end:
    in_data=kind==11;break
   pos=end
  if not in_data:raise ValueError('Refusing to edit executable WASM code: '+name)
  if backup:
   saved=backup/name;saved.parent.mkdir(parents=True,exist_ok=True)
   if not saved.exists():saved.write_bytes(data)
  changed=data[:offset]+QUIET+data[offset+len(FORMAT):]
  path.write_bytes(changed)
  rows.append({'path':name,'dataSectionFormatOffset':offset,'bytesChanged':1,'beforeSHA256':before,'sha256':hashlib.sha256(changed).hexdigest(),'codeExportsAndLengthsUnchanged':True})
 return rows
if __name__=='__main__':
 q=ROOT/'work/errors-art-132';q.mkdir(parents=True,exist_ok=True)
 rows=ensure_quiet_errors(backup=q/'before');(q/'native-presentation.json').write_text(json.dumps(rows,indent=2));print(json.dumps(rows),flush=True)
