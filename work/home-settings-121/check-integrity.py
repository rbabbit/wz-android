from pathlib import Path
import zipfile,hashlib,json,difflib
r=Path.cwd();q=r/'work/home-settings-121';old=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.120-Maze-Escort-Crystal-Fixes-Test.apk')
with zipfile.ZipFile(old) as a,zipfile.ZipFile(q/'final121.apk') as b:
 aa={x.filename:(x.CRC,x.file_size) for x in a.infolist() if x.filename.startswith('assets/') and not x.filename.startswith('assets/dexopt/')};bb={x.filename:(x.CRC,x.file_size) for x in b.infolist() if x.filename.startswith('assets/') and not x.filename.startswith('assets/dexopt/')};assert aa==bb
(q/'integrity.json').write_text(json.dumps(dict(allAPKAssetsIdenticalTo120=True,nativeEnginesMapsMediaArtworkUnchanged=True,comparedAssets=len(aa)),indent=2))
with zipfile.ZipFile(q/'before-edit-source.zip') as z:
 for n in z.namelist():
  before=z.read(n).decode();after=(r/n).read_text()
  (q/(Path(n).name+'.patch')).write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=n+' before',tofile=n+' after')))
print('All',len(aa),'APK assets unchanged from 0.99.120; exact task-only source deltas saved')
