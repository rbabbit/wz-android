"""Complete156 source over the preserved CRC/hash-verified155 source archive."""
from pathlib import Path
import copy,zipfile,json,hashlib
R=Path(__file__).resolve().parents[1];Q=R/'work/line-build-156'
O=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs')
base=O/'Warzone-2100-Android-0.99.155-Settings-Menu-Size-Test-Source.zip'
out=O/'Warzone-2100-Android-0.99.156-Line-Build-Test-Source.zip'
assert not out.exists(),'Preserve earlier deliveries'
assert json.loads((Q/'VERIFICATION.json').read_text())['requiredFinalChecksPassed']
names=['AGENTS.md','app/build.gradle.kts','README-LINE-BUILD-0.99.156.md']
names += [v['path'] for v in json.loads((Q/'APK-SOURCE-MATCH.json').read_text())['changedAssets']]
names += [p.relative_to(R).as_posix() for p in (R/'tools').glob('*line-build*156*')]
names += [p.relative_to(R).as_posix() for p in Q.iterdir() if p.is_file() and p.suffix in ['.json','.png','.py','.txt','.log','.md','.js'] and p.name not in ['SOURCE.json','SOURCE-VERIFIED.json']]
names=list(dict.fromkeys(names))
manifest={n:hashlib.sha256((R/n).read_bytes()).hexdigest()for n in names}
with zipfile.ZipFile(base)as old,base.open('rb')as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True)as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset);last={e.filename:e.header_offset for e in entries}
 for i,e in enumerate(entries):
  if e.filename in names or last[e.filename]!=e.header_offset:continue
  end=entries[i+1].header_offset if i+1<len(entries)else old.start_dir;raw.seek(e.header_offset)
  clone=copy.copy(e);clone.header_offset=new.fp.tell();left=end-e.header_offset
  while left:
   b=raw.read(min(8*1024*1024,left));assert b,'Unexpected source archive end';new.fp.write(b);left-=len(b)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in names:new.write(R/n,n)
 new.writestr('LINE-BUILD-156-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
(Q/'SOURCE.json').write_text(json.dumps({'path':str(out),'bytes':out.stat().st_size,'overlaidFiles':len(names),'priorSourcePreserved':True},indent=2))
print(out,out.stat().st_size,flush=True)
