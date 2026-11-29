"""Deliver exact locally verified APK and complete matching source; no publishing."""
from pathlib import Path
import copy,datetime,hashlib,json,shutil,zipfile
R=Path.cwd();Q=R/'work/mp-family-129';D=Path('C:/Users/punke/Downloads');RELEASES=Path('C:/timerApp/releases')
def sha(path):
 with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
verification=json.loads((Q/'VERIFICATION.json').read_text());assert verification['allFinalChecksPassed'] and verification['installedMatches']
assert sha(Q/'final129.apk')==verification['sha256']
apk=D/'Warzone-2100-Android-0.99.129-Lobby-Family-Test.apk'
if apk.exists():assert sha(apk)==verification['sha256']
else:shutil.copy2(Q/'final129.apk',apk)
assert sha(apk)==verification['sha256']
apk.with_suffix('.apk.sha256').write_text(verification['sha256']+'  '+apk.name+'\n')
name='README-MULTIPLAYER-LOBBY-FAMILY-0.99.129.md'
doc='docs/qa/MULTIPLAYER-LOBBY-FAMILY-0.99.129-2026-11-29.md'
(R/doc).parent.mkdir(parents=True,exist_ok=True);shutil.copy2(R/name,R/doc)
names={'AGENTS.md','app/build.gradle.kts',name,doc,
 'app/src/main/assets/multiplayer/lobby-http.js','app/src/main/assets/multiplayer/session.js',
 'app/src/main/assets/multiplayer/warzone2100.js','app/src/main/assets/multiplayer/warzone2100.wasm',
 'app/src/main/java/com/rbabbit/blocknight/warzone/CronetLobbyHttp.java',
 'app/src/main/java/com/rbabbit/blocknight/warzone/FamilyLobbyHttp.java',
 'app/src/main/java/com/rbabbit/blocknight/warzone/MultiplayerActivity.java',
 'app/src/main/assets/legal/android/OKHTTP-LICENSE.txt','app/src/main/assets/legal/android/OKIO-LICENSE.txt',
 'app/src/main/assets/legal/android/LOBBY-FAMILY-129-NOTICES.txt'}
for folder in [Q,R/'vendor/native-129',R/'work/lobby-details-128']:
 for p in folder.rglob('*'):
  if p.is_file() and p.suffix not in {'.apk','.idsig','.zip','.pyc'} and '__pycache__' not in p.parts and p.name!='DELIVERY.json':
   names.add(p.relative_to(R).as_posix())
manifest={n:sha(R/n) for n in sorted(names)}
base=RELEASES/'Warzone-2100-Android-0.99.128-TCP-Connect-Source.zip'
source=RELEASES/'Warzone-2100-Android-0.99.129-Lobby-Family-Source.zip'
assert not source.exists(),'Preserve existing archive; use a new delivery name'
print('Exact APK copied. Packaging retained complete source plus129 changes/evidence',flush=True)
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,e in enumerate(entries):
  if e.filename in names:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir
  raw.seek(e.header_offset);clone=copy.copy(e);clone.header_offset=new.fp.tell();left=end-e.header_offset
  while left:
   data=raw.read(min(4*1024*1024,left));assert data;new.fp.write(data);left-=len(data)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in sorted(names):new.write(R/n,n)
 new.writestr('LOBBY-FAMILY-129-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
print('Checking matching source entries',flush=True)
with zipfile.ZipFile(source) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
record=dict(version='0.99.129',versionCode=95000229,apk=str(apk),apkSHA256=sha(apk),apkBytes=apk.stat().st_size,
 source=str(source),sourceSHA256=sha(source),sourceBytes=source.stat().st_size,completeSourcePreserved=True,
 exactAPKVerified=True,normalDemoAds=True,realArcWaveWaitingRoomVerified=True,realCarrierVerified=False,
 publicInternetIPv6Verified=False,published=False,recordedUTC=datetime.datetime.now(datetime.timezone.utc).isoformat())
(Q/'DELIVERY.json').write_text(json.dumps(record,indent=2));source.with_suffix('.zip.sha256').write_text(record['sourceSHA256']+'  '+source.name+'\n')
print(json.dumps(record,indent=2),flush=True)
