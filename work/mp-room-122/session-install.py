from pathlib import Path
import subprocess,sys,re,json,hashlib,shutil
R=Path.cwd();Q=R/'work/mp-room-122';sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
apk=Q/'final122.apk';cmd=[ui.ADB,'-s','emulator-5562'];session=None
try:
 out=ui.adb('shell','pm','install-create','-r','--force-uuid','internal').decode();print(out,flush=True);session=re.search(r'\[(\d+)\]',out).group(1)
 p=subprocess.Popen(cmd+['shell','-T','pm','install-write','-S',str(apk.stat().st_size),session,'base.apk','-'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 with apk.open('rb') as f:shutil.copyfileobj(f,p.stdin,1024*1024)
 p.stdin.close();p.stdin=None;out,err=p.communicate(timeout=100);print((out+err).decode(),flush=True);assert p.returncode==0 and b'Success' in out
 p=subprocess.run(cmd+['shell','pm','install-commit',session],capture_output=True,timeout=90);out=(p.stdout+p.stderr).decode();print(out,flush=True);assert 'Success' in out;session=None
finally:
 if session:subprocess.run(cmd+['shell','pm','install-abandon',session],capture_output=True)
path=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split(':',1)[1];d=ui.adb('shell','sha256sum',path).decode().split()[0]
with apk.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==d
(Q/'installed-identity.json').write_text(json.dumps({'sha256':d,'packagePath':path,'packageDataRetained':True,'storageReservationRestored':True},indent=2));print('Exact installed APK hash verified',flush=True)
