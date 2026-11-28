from pathlib import Path
import sys,subprocess,json,hashlib,shutil
r=Path.cwd();q=r/'work/maze-crystal-fixes-120';sys.path.insert(0,str(r/'qa/war-table-09985'));import ui
apk=q/'final120.apk';assert not apk.exists();shutil.copyfile(r/'app/build/outputs/apk/release/app-release.apk',apk)
print(ui.adb('shell','pm','uninstall','-k','com.rbabbit.warzonetowers.lab').decode(),flush=True)
keys=['sys_storage_threshold_percentage','sys_storage_threshold_max_bytes'];old={k:ui.adb('shell','settings','get','global',k).decode().strip() for k in keys};record={'original':old,'purpose':'Owned emulator large APK installation only; app data retained'}
try:
 ui.adb('shell','settings','put','global',keys[0],'1');ui.adb('shell','settings','put','global',keys[1],'1048576')
 p=subprocess.run([ui.ADB,'-s','emulator-5562','install','-r','--force-uuid','internal',str(apk)],capture_output=True,text=True,timeout=180);record['result']=p.returncode;record['output']=p.stdout+p.stderr;print(record['output'],flush=True)
finally:
 for k,v in old.items():
  if v=='null':ui.adb('shell','settings','delete','global',k)
  else:ui.adb('shell','settings','put','global',k,v)
 record['restored']={k:ui.adb('shell','settings','get','global',k).decode().strip() for k in keys};(q/'final-install-reservation.json').write_text(json.dumps(record,indent=2));assert record['restored']==old
assert p.returncode==0
path=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split(':',1)[1];deviceHash=ui.adb('shell','sha256sum',path).decode().split()[0]
with apk.open('rb') as f:localHash=hashlib.file_digest(f,'sha256').hexdigest()
assert deviceHash==localHash;(q/'installed-identity.json').write_text(json.dumps({'sha256':localHash,'packagePath':path,'packageDataRetained':True,'storageReservationRestored':True},indent=2));print('Final exact APK hash matched',flush=True)
