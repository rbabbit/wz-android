from pathlib import Path
import copy,hashlib,json,zipfile,shutil,datetime
R=Path.cwd();Q=R/'work/mp-polish-124'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.123-Maze-Intelligence-Fix-Source.zip');apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.124-Multiplayer-Polish-Test.apk');out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.124-Multiplayer-Polish-Source.zip');frozen=Path('C:/timerApp/releases/0.99.124-multiplayer-polish')
assert not apk.exists() and not out.exists() and not frozen.exists();frozen.mkdir()
check=json.loads((Q/'verification-complete.json').read_text());identity=json.loads((Q/'installed-identity.json').read_text());assert sha(Q/'final124.apk')==check['apkSHA256']==identity['sha256']
shutil.copyfile(Q/'final124.apk',apk);shutil.copyfile(apk,frozen/apk.name)
names=set(json.loads((Q/'scope.json').read_text())['files']);names.update(['app/src/main/assets/multiplayer/session.js','app/src/main/assets/multiplayer/engine.html','AGENTS.md','README-MULTIPLAYER-POLISH-0.99.124.md','docs/qa/MULTIPLAYER-POLISH-0.99.124-2026-11-28.md','design-qa.md'])
for n in ['map-trifold','gear-six','binoculars','chat']:names.add('app/src/main/assets/warzone/ui/icons/'+n+'.svg')
names.update(p.relative_to(R).as_posix() for p in Q.iterdir() if p.is_file() and p.suffix in {'.py','.cjs','.java','.json','.jsonl','.md','.png'})
manifest={n:sha(R/n) for n in sorted(names)}
record={'version':'0.99.124','versionCode':95000224,'apk':str(apk),'apkSHA256':sha(apk),'source':str(out),'testStartUTC':'2026-11-28T17:03:49.362212+00:00','testEndUTC':check['endedUTC'],'finalAPKInstalledSHA256':identity['sha256'],'normalDemoAds':True,'nativeAndMediaUnchanged':True,'homeSourceUnchanged':True,'publication':False,'verification':check,'visualQA':'design-qa.md: passed; see disclosed P3 texture/density differences','createdUTC':datetime.datetime.now(datetime.timezone.utc).isoformat()}
print('Packaging complete source from retained123 archive plus matching scoped files.',flush=True)
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,entry in enumerate(entries):
  if entry.filename in names:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(entry.header_offset);clone=copy.copy(entry);clone.header_offset=new.fp.tell();left=end-entry.header_offset
  while left:
   block=raw.read(min(4*1024*1024,left));assert block;new.fp.write(block);left-=len(block)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in sorted(names):new.write(R/n,n)
 new.writestr('MP-POLISH-124-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2));new.writestr('MP-POLISH-124-DELIVERY.json',json.dumps(record,indent=2))
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for n,digest in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==digest,n
record.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True)
(Q/'DELIVERY.json').write_text(json.dumps(record,indent=2));(frozen/'DELIVERY.json').write_bytes((Q/'DELIVERY.json').read_bytes());print(json.dumps({k:v for k,v in record.items() if k in ['apk','apkSHA256','source','sourceSHA256','testStartUTC','testEndUTC','apkBytes','sourceBytes','completeSourcePreserved']},indent=2))
