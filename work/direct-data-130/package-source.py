from pathlib import Path
import json,hashlib,zipfile,copy,datetime
R=Path.cwd();Q=R/'work/direct-data-130';P=R/'work/publication-130'
base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.129-Lobby-Family-Source.zip')
target=Path('C:/timerApp/releases/0.99.130-local/Warzone-2100-Android-0.99.130-Complete-Source.zip');assert not target.exists()
def sha(path):
 with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
names={'AGENTS.md','README.md','README-SMALL-APK-0.99.130.md','docs/qa/SMALL-APK-0.99.130-2026-11-29.md','app/build.gradle.kts','app/src/main/assets/direct-game-data.json','tools/build-normal-apk.py','tools/build-play-release.py','tools/prepare-direct-data.py'}
for f in ['DirectGameData','DirectDataBootstrap','GameAssets','MainActivity','MultiplayerActivity','MusicPackStore']:names.add('app/src/main/java/com/rbabbit/blocknight/warzone/'+f+'.java')
for folder in [Q,P]:
 for p in folder.rglob('*'):
  if p.is_file() and not any(t in p.parts for t in ['payload','classes','dex','__pycache__']) and p.suffix not in {'.apk','.aab','.apks','.zip','.jks','.keystore','.idsig','.pyc','.class','.dex','.index'} and p.name!='DELIVERY.json':names.add(p.relative_to(R).as_posix())
manifest={n:sha(R/n) for n in sorted(names)}
print('Packaging complete retained source plus130 data-delivery implementation',flush=True)
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,e in enumerate(entries):
  if e.filename in names:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(e.header_offset);clone=copy.copy(e);clone.header_offset=new.fp.tell();left=end-e.header_offset
  while left:
   data=raw.read(min(4*1024*1024,left));assert data;new.fp.write(data);left-=len(data)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in sorted(names):new.write(R/n,n)
 new.writestr('SMALL-APK-130-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
print('Checking source entries and all nine retained data sources',flush=True)
with zipfile.ZipFile(target) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
 for e in json.loads((Q/'PAYLOAD.json').read_text())['files']:
  n=('app/src/main/assets/' if e['path']=='warzone/music/music.data' else 'warzone-data/src/main/assets/')+e['path']
  assert z.getinfo(n).file_size==e['bytes']
  with z.open(n) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==e['sha256'],n
record={'version':'0.99.130','smallAPK':json.loads((Q/'small-BUILD.json').read_text()),'playAAB':json.loads((Q/'play-BUILD.json').read_text()),'completeSource':str(target),'completeSourceBytes':target.stat().st_size,'completeSourceSHA256':sha(target),'dataSourceBytesVerified':696961614,'github':json.loads((P/'github-source-verified.json').read_text()),'APKPublished':False,'feedChanged':False,'dataPublishedAndMirrored':True,'userApprovedExactSmall130':False,'recordedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(Q/'DELIVERY.json').write_text(json.dumps(record,indent=2));target.with_suffix('.zip.sha256').write_text(record['completeSourceSHA256']+'  '+target.name+'\n');print(json.dumps(record),flush=True)
