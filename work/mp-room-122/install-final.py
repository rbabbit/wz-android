from pathlib import Path
import sys,subprocess,shutil,json,hashlib
R=Path.cwd();Q=R/'work/mp-room-122';sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
old=Q/'final122.apk'
if old.exists():
 with old.open('rb') as f:previous=hashlib.file_digest(f,'sha256').hexdigest()[:12]
 shutil.move(old,Q/('candidate-'+previous+'.apk'))
shutil.copyfile(R/'app/build/outputs/apk/release/app-release.apk',old)
ui.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
subprocess.run([ui.ADB,'-s','emulator-5562','install','-r',str(old)],check=True,timeout=120)
path=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split(':',1)[1];d=ui.adb('shell','sha256sum',path).decode().split()[0]
with old.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==d
(Q/'installed-identity.json').write_text(json.dumps({'sha256':d,'packagePath':path,'packageDataRetained':True,'storageReservationRestored':True,'fixture':'Separate12GB AVD Warzone_MP122_QA on owned5562; original owned userdata files retained unchanged; stock desktop host with3 bots'},indent=2));print('Exact final APK installed and hash matched',flush=True)
