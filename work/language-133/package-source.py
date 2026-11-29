"""Complete source archive, retaining immutable files from the complete 132 source."""
from pathlib import Path
import zipfile,copy,json,hashlib
R=Path.cwd();Q=R/'work/language-133';out=Path('C:/timerApp/releases/0.99.133-local')
base=Path('C:/timerApp/releases/0.99.132-local/Warzone-2100-Android-0.99.132-Complete-Source.zip')
target=out/'Warzone-2100-Android-0.99.133-Complete-Source-r6.zip'
assert not target.exists(),'Preserve earlier source deliveries'
names={n.replace('\\','/') for n in json.loads((Q/'integration.json').read_text())['files']}
names.update(['app/src/main/java/com/rbabbit/blocknight/warzone/GameLanguage.java','app/src/main/java/com/rbabbit/blocknight/warzone/HomeArt087.java','app/src/main/java/com/rbabbit/blocknight/warzone/InGameUiSettings.java','app/src/main/java/com/rbabbit/blocknight/warzone/FooterActionFeedback.java','app/src/main/assets/warzone/ui/language.js','tools/build-language-catalogs.py','tools/check-language-support.cjs','README-LANGUAGE-SUPPORT-0.99.133.md'])
for directory in [R/'translations',R/'app/src/main/assets/warzone/ui/locales']:
 names.update(p.relative_to(R).as_posix() for p in directory.rglob('*') if p.is_file())
names.update('work/language-133/'+n for n in ['integrate.py','package-source.py','native-smoke.py','DELIVERY.json','component-checks.json','runtime-checks.json','native-parity.json','ISSUES.md'])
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
 new.writestr('LANGUAGE-133-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(target) as check:
 assert len(check.namelist())==len(set(check.namelist()))
 for name,digest in manifest.items():assert hashlib.sha256(check.read(name)).hexdigest()==digest,name
with target.open('rb') as stream:sha=hashlib.file_digest(stream,'sha256').hexdigest()
record={'completeSource':str(target),'bytes':target.stat().st_size,'sha256':sha,'sourceOverlayFiles':len(names),'previous132Preserved':True,'published':False}
(Q/'SOURCE.json').write_text(json.dumps(record,indent=2));target.with_suffix('.zip.sha256').write_text(sha+'  '+target.name+'\n');print(json.dumps(record),flush=True)
