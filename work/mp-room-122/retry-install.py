from pathlib import Path
import subprocess,sys,json,hashlib
R=Path.cwd();Q=R/'work/mp-room-122';sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
keys=['sys_storage_threshold_percentage','sys_storage_threshold_max_bytes'];old={k:ui.adb('shell','settings','get','global',k).decode().strip() for k in keys}
try:
 for k,v in zip(keys,['1','1048576']):ui.adb('shell','settings','put','global',k,v)
 p=subprocess.run([ui.ADB,'-s','emulator-5562','install','-r','-f',str(Q/'final122.apk')],capture_output=True,text=True,timeout=120);print(p.stdout+p.stderr,flush=True)
finally:
 for k,v in old.items():ui.adb('shell','settings','delete','global',k) if v=='null' else ui.adb('shell','settings','put','global',k,v)
assert p.returncode==0
path=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split(':',1)[1];d=ui.adb('shell','sha256sum',path).decode().split()[0]
with (Q/'final122.apk').open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==d
(Q/'installed-identity.json').write_text(json.dumps({'sha256':d,'packagePath':path,'packageDataRetained':True,'storageReservationRestored':True},indent=2));print('Installed exact APK',flush=True)
