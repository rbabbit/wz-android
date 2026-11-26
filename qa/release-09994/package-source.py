"""Preserve the complete accepted source, overlay release records, verify full ZIP CRCs."""
from pathlib import Path
import copy,hashlib,json,zipfile
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
B=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.93-Maze-Voice-Source.zip')
O=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.94-Release-Source.zip')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 assert not O.exists(),'Preserve existing source archives'
 assert all(json.loads((Q/n).read_text())['passed'] for n in ['integrity.json','web-runtime.json','bundle-check.json','play-runtime.json','restored.json'])
 names={'.gitignore','AGENTS.md','README.md','app/build.gradle.kts','docs/releases/0.99.94.md'}
 for p in Q.rglob('*'):
  if p.is_file() and p.suffix.lower() not in {'.apk','.aab','.apks','.zip','.pyc','.class','.dex'} and '__pycache__' not in p.parts and p.name not in {'source-package.json','github-release.json','DELIVERY.json'}:names.add(p.relative_to(R).as_posix())
 manifest={n:sha(R/n) for n in sorted(names)}
 with zipfile.ZipFile(B) as old,B.open('rb') as raw,zipfile.ZipFile(O,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
  oldnames=set(old.namelist())
  for root in ['app/src/main/java','app/src/main/assets','app/src/main/res','app/src/playRelease','warzone-data/src/main/assets']:
   for p in (R/root).rglob('*'):
    if p.is_file():
     n=p.relative_to(R).as_posix();assert n in oldnames,n
     import zlib
     crc=0
     with p.open('rb') as f:
      while block:=f.read(4*1024*1024):crc=zlib.crc32(block,crc)
     e=old.getinfo(n);assert (e.CRC,e.file_size)==(crc,p.stat().st_size),n
  entries=sorted(old.infolist(),key=lambda e:e.header_offset)
  for i,e in enumerate(entries):
   if e.filename in names:continue
   end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(e.header_offset);cloned=copy.copy(e);cloned.header_offset=new.fp.tell();remaining=end-e.header_offset
   while remaining:
    b=raw.read(min(4*1024*1024,remaining));assert b;new.fp.write(b);remaining-=len(b)
   new.filelist.append(cloned);new.NameToInfo[cloned.filename]=cloned;new.start_dir=new.fp.tell();new._didModify=True
  for n in sorted(names):new.write(R/n,n)
  new.writestr('RELEASE-09994-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
 with zipfile.ZipFile(O) as z:
  assert len(z.infolist())==len(set(z.namelist()))
  for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
  assert z.testzip() is None
 result={'source':str(O),'bytes':O.stat().st_size,'sha256':sha(O),'completeAcceptedSourcePreserved':True,'allRuntimeInputsCheckedAgainst093Archive':True,'zipCRCVerified':True,'privateSigningInputsIncluded':False}
 (Q/'source-package.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
