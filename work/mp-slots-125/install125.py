from pathlib import Path
import shutil,sys,subprocess,json,hashlib,time
R=Path.cwd();Q=R/'work/mp-slots-125';apk=Q/'final125.apk'
if not apk.exists():shutil.copyfile(R/'app/build/outputs/apk/release/app-release.apk',apk)
sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
p=subprocess.run([ui.ADB,'-s','emulator-5562','install','-r','--force-uuid','internal',str(apk)],capture_output=True,text=True,timeout=180);print(p.stdout+p.stderr);assert p.returncode==0
path=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split(':',1)[1];d=ui.adb('shell','sha256sum',path).decode().split()[0]
assert hashlib.file_digest(apk.open('rb'),'sha256').hexdigest()==d
(Q/'installed-identity.json').write_text(json.dumps({'sha256':d,'time':time.time(),'dataRetained':True,'packagePath':path},indent=2));print('Exact APK installed and SHA verified')
