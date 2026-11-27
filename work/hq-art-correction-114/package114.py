from pathlib import Path
import copy,datetime,hashlib,json,shutil,zipfile
r=Path.cwd();q=r/'work/hq-art-correction-114'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=[json.loads(x) for x in (q/'checks.jsonl').read_text().splitlines() if x.strip()]
assert rows and all(x['passed'] for x in rows)
required={'Exact installed APK','Correct official HQ artwork loaded','Direct Build-close-Build regression','Focused checks finished before original ceiling','Actual screenshots inspected'}
for name in ['wide-right','wide-left','wide-up-after-Build-return','compact-down','compact-right-after-return']:
 required.update(name+' '+suffix for suffix in ['native MOVE while physically held','actual unit positions changed','release clears MOVE'])
passed={x['name'] for x in rows};assert required<=passed,required-passed
completed=json.loads((q/'test-completed.json').read_text())['completedUtc']
assert datetime.datetime.fromisoformat(completed).timestamp()<datetime.datetime.fromisoformat('2026-11-27T18:35:18+00:00').timestamp()
identity=json.loads((q/'installed-identity.json').read_text());source_apk=q/'final114.apk';assert sha(source_apk)==identity['sha256']
base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.113-Campaign-Build-Fixes-Source.zip')
assert sha(base)=='b8fa207a16da7d21de633be28dbfde00a602b4e090a839cf06e5e020465d1300'
names={'app/build.gradle.kts','app/src/main/assets/warzone/build-icons/A0CommandCentre.png','tools/build-native-patrol.py','AGENTS.md','README-CAMPAIGN-STEERING-HQ-0.99.114.md','docs/qa/CAMPAIGN-BUILD-CONTROLS-0.99.113-2026-11-27.md','docs/qa/CAMPAIGN-STEERING-HQ-0.99.114-2026-11-27.md'}
names.update('app/src/main/assets/warzone/warzone2100'+suffix+'.js' for suffix in ['', '-campaign','-ffa','-challenge','-duel'])
names.add('app/src/main/assets/warzone/warzone2100.wasm')
for folder in ['vendor/native-steering-114/generated','vendor/native-steering-114/logs','vendor/native-patrol/source']:
 names.update(p.relative_to(r).as_posix() for p in (r/folder).rglob('*') if p.is_file())
names.add('vendor/native-steering-114/raw/shared/steering-build.json')
for p in q.iterdir():
 if p.is_file() and p.suffix in {'.py','.js','.json','.jsonl','.md','.log','.png','.xml'}:names.add(p.relative_to(r).as_posix())
for name in names:assert (r/name).is_file(),name
with zipfile.ZipFile(source_apk) as z:
 for name in names:
  if '/assets/' in name:assert z.read('assets/'+name.split('/assets/')[1])==(r/name).read_bytes(),name
verification={'version':'0.99.114','exactInstalledAPK_SHA256':identity['sha256'],'checks':rows,'testingStoppedUtc':completed,'originalCeilingUtc':'2026-11-27T18:35:18+00:00','stoppedWhenChecksComplete':True,'fixture':'Owned emulator5562 temporary userdata, retained normal Alpha Campaign checkpoint. No seeded units/buildings/progress. External read-only observer; physical ADB input.','viewports':['2400x1080','1280x720'],'limits':['No full campaign mission, long production or multiplayer gameplay pass.','Shared native engine is also used by FFA/Challenge/Duel; those mode journeys were not re-tested. Towers and multiplayer engine assets retained.'],'artIdentity':json.loads((q/'ART-IDENTITY.json').read_text())}
(q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2));names.add('work/hq-art-correction-114/VERIFICATION.json')
apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.114-Campaign-Steering-HQ-Test.apk');out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.114-Campaign-Steering-HQ-Source.zip');frozen=Path('C:/timerApp/releases/0.99.114-campaign-steering-hq')
assert not apk.exists() and not out.exists() and not frozen.exists(),'Preserve existing artifacts'
frozen.mkdir();shutil.copyfile(source_apk,apk);shutil.copyfile(source_apk,frozen/apk.name)
delivery={'version':'0.99.114','apk':str(apk),'apkSHA256':identity['sha256'],'source':str(out),'normalDemoAds':True,'retainedSigningIdentity':True,'exactInstalledAPK':True,'testingStoppedUtc':completed,'publication':False}
manifest={n:sha(r/n) for n in sorted(names)}
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,entry in enumerate(entries):
  if entry.filename in names:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir
  raw.seek(entry.header_offset);clone=copy.copy(entry);clone.header_offset=new.fp.tell();left=end-entry.header_offset
  while left:
   block=raw.read(min(4*1024*1024,left));assert block;new.fp.write(block);left-=len(block)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for name in sorted(names):new.write(r/name,name)
 new.writestr('CAMPAIGN-STEERING-HQ-114-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2));new.writestr('CAMPAIGN-STEERING-HQ-114-DELIVERY.json',json.dumps(delivery,indent=2))
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest,name
delivery.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True,overlayFiles=len(names))
(q/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'VERIFICATION.json').write_bytes((q/'VERIFICATION.json').read_bytes());print(json.dumps(delivery,indent=2),flush=True)
