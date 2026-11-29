"""Save matching complete source using the retained130 archive; no test run."""
from pathlib import Path
import zipfile,copy,json,hashlib
R=Path.cwd();Q=R/'work/build-preview-131';out=Path('C:/timerApp/releases/0.99.131-local')
base=Path('C:/timerApp/releases/0.99.130-local/Warzone-2100-Android-0.99.130-Complete-Source.zip')
target=out/'Warzone-2100-Android-0.99.131-Complete-Source.zip'
assert not target.exists()
names={'AGENTS.md','app/build.gradle.kts','app/src/main/assets/warzone/ui/build-display.js','app/src/main/assets/warzone-command-pages.js','app/src/main/assets/warzone/ui/command-pages.css','app/src/main/assets/warzone/ui/towers-commands.css','app/src/main/assets/warzone/ui/command-wheel.css','README-SIMPLE-BUILD-PREVIEW-0.99.131.md','work/build-preview-131/build131.py','work/build-preview-131/package-source.py','work/build-preview-131/DELIVERY.json'}
manifest={n:hashlib.sha256((R/n).read_bytes()).hexdigest() for n in sorted(names)}
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,e in enumerate(entries):
  if e.filename in names:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(e.header_offset);clone=copy.copy(e);clone.header_offset=new.fp.tell();left=end-e.header_offset
  while left:
   data=raw.read(min(4*1024*1024,left))
   if not data:raise RuntimeError('Source archive ended early')
   new.fp.write(data);left-=len(data)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in sorted(names):new.write(R/n,n)
 new.writestr('SIMPLE-BUILD-131-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
with target.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
record={'completeSource':str(target),'bytes':target.stat().st_size,'sha256':sha,'testsRun':False,'previous130Preserved':True}
(Q/'SOURCE.json').write_text(json.dumps(record,indent=2));target.with_suffix('.zip.sha256').write_text(sha+'  '+target.name+'\n');print(json.dumps(record),flush=True)
