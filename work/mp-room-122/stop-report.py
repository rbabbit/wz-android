from pathlib import Path
import zipfile,json,hashlib,datetime
R=Path.cwd();Q=R/'work/mp-room-122';apk=Q/'final122.apk';old=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.121-Home-Settings-Test.apk')
allowed={'assets/multiplayer/'+x for x in ['index.html','room-ui.js','room-ui.css','native-ui-adapter.js','warzone2100.js','warzone2100.wasm']}
with zipfile.ZipFile(old) as a,zipfile.ZipFile(apk) as b:
 changed=[n for n in set(a.namelist())|set(b.namelist()) if n.startswith('assets/') and (n not in a.namelist() or n not in b.namelist() or a.getinfo(n).CRC!=b.getinfo(n).CRC)]
 assert all(n in allowed or n.startswith(('assets/multiplayer/room-art/','assets/dexopt/')) for n in changed),changed
v={'version':'0.99.122','testingStoppedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'deadlineUTC':'2026-11-28T12:59:37Z','nativeCompileAndLinkPassed':True,'releaseBuildAndRetainedSignaturePassed':True,'assetsChanged':changed,'homeAndOfflineAssetsUnchanged':True,'exactAPKEmulatorVerified':False,'blocker':'Owned emulator insufficient installation storage. App data retained with uninstall -k. New APK is NOT a verified delivery. Native team, position, chat, keyboard and final visual checks remain unverified.','publication':False}
with apk.open('rb') as f:v['apkSHA256']=hashlib.file_digest(f,'sha256').hexdigest()
(Q/'VERIFICATION-INCOMPLETE.json').write_text(json.dumps(v,indent=2));print(json.dumps(v,indent=2))
