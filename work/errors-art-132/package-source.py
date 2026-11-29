from pathlib import Path
import zipfile,copy,json,hashlib
R=Path.cwd();Q=R/'work/errors-art-132';out=Path('C:/timerApp/releases/0.99.132-local')
base=Path('C:/timerApp/releases/0.99.131-local/Warzone-2100-Android-0.99.131-Complete-Source.zip')
target=out/'Warzone-2100-Android-0.99.132-Complete-Source.zip'
assert not target.exists(),'Preserve previous source delivery'
names={'AGENTS.md','app/build.gradle.kts','app/src/main/assets/warzone-command-pages.js','app/src/main/assets/warzone/ui/command-wheel.js','app/src/main/assets/warzone/ui/quiet-errors.js','app/src/main/assets/warzone/unit-icons/Heavy-Gunner.gif','app/src/main/assets/warzone/unit-icons/PROVENANCE.md','app/src/main/assets/multiplayer/engine.html','app/src/main/assets/multiplayer/session.js','app/src/main/java/com/rbabbit/blocknight/warzone/MainActivity.java','tools/quiet_engine_errors.py','tools/build-normal-apk.py','tools/build-play-release.py','README-QUIET-ERRORS-0.99.132.md','work/errors-art-132/build132.py','work/errors-art-132/edit-launchers.py','work/errors-art-132/package-source.py','work/errors-art-132/DELIVERY.json','work/errors-art-132/native-presentation.json'}
names.update('app/src/main/assets/warzone/'+n for n in ['index.html','index-campaign.html','index-ffa.html','index-challenge.html','index-duel.html','index-survival.html','warzone2100.wasm','warzone2100-towers-052.wasm'])
names.update(['app/src/main/assets/multiplayer/warzone2100.wasm','warzone-data/src/main/assets/warzone/escort/warzone2100-towers-052.wasm'])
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
 new.writestr('QUIET-ERRORS-132-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
with target.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
record={'completeSource':str(target),'bytes':target.stat().st_size,'sha256':sha,'testsRun':False,'previous131Preserved':True}
(Q/'SOURCE.json').write_text(json.dumps(record,indent=2));target.with_suffix('.zip.sha256').write_text(sha+'  '+target.name+'\n');print(json.dumps(record),flush=True)
