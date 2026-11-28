from pathlib import Path
import copy,hashlib,json,shutil,zipfile,datetime
R=Path.cwd();Q=R/'work/maze-intelligence-123'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.122-Multiplayer-Waiting-Room-Source.zip')
apk_source=R/'app/build/outputs/apk/release/app-release.apk'
apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.123-Maze-Intelligence-Fix-Test.apk')
out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.123-Maze-Intelligence-Fix-Source.zip')
frozen=Path('C:/timerApp/releases/0.99.123-maze-intelligence-fix')
assert not apk.exists() and not out.exists() and not frozen.exists()
frozen.mkdir();shutil.copyfile(apk_source,apk);shutil.copyfile(apk_source,frozen/apk.name)
record={'version':'0.99.123','versionCode':95000223,'apk':str(apk),'apkSHA256':sha(apk),'source':str(out),'normalDemoAds':True,'retainedSigningIdentity':True,'runtimeTesting':'NOT RUN: expressly prohibited by user. No emulator operation, gameplay or visual verification.','changes':['Maze-only CSS hides the retained build picker while Intelligence is opening, open or closing.','Release version/code updated.'],'previewGeometry':'Unchanged; no live alignment claim.','publication':False,'completedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(Q/'BUILD-NOTES.json').write_text(json.dumps(record,indent=2))
names={'app/build.gradle.kts','app/src/main/assets/warzone/ui/command-wheel.css','AGENTS.md','README-MAZE-INTELLIGENCE-0.99.123.md'}
names.update(p.relative_to(R).as_posix() for p in Q.iterdir() if p.is_file() and p.suffix in {'.py','.json'})
manifest={n:sha(R/n) for n in sorted(names)}
print('Packaging matching complete source; no runtime tests',flush=True)
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,entry in enumerate(entries):
  if entry.filename in names:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(entry.header_offset);clone=copy.copy(entry);clone.header_offset=new.fp.tell();left=end-entry.header_offset
  while left:
   block=raw.read(min(4*1024*1024,left));assert block;new.fp.write(block);left-=len(block)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in sorted(names):new.write(R/n,n)
 new.writestr('MAZE-INTELLIGENCE-123-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2));new.writestr('MAZE-INTELLIGENCE-123-DELIVERY.json',json.dumps(record,indent=2))
record.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True)
(Q/'DELIVERY.json').write_text(json.dumps(record,indent=2));(frozen/'DELIVERY.json').write_bytes((Q/'DELIVERY.json').read_bytes());print(json.dumps(record,indent=2),flush=True)
