import check100 as stop
stop.adb('shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p','com.rbabbit.warzonetowers.lab','--es','id','stop','--ez','stop','true')
import check100 as q,hashlib,json
apk=q.Path('C:/timerApp/releases/0.99.100-notifications/Warzone-2100-Android-0.99.100-Notifications-3.apk')
import shutil
shutil.copyfile(q.R/'app/build/outputs/apk/release/app-release.apk',apk)
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');print(q.adb('shell','pm','uninstall','-k','com.rbabbit.warzonetowers.lab').decode());print(q.adb('install','-r',str(apk),timeout=150).decode())
p=q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1];h=q.adb('shell','sha256sum',p).decode().split()[0]
with apk.open('rb') as f:assert h==hashlib.file_digest(f,'sha256').hexdigest()
(q.O/'installed-3.json').write_text(json.dumps({'apk':str(apk),'sha256':h,'installedMatches':True},indent=2))
print(q.adb('install','-r',str(q.R/'qa/notifications-live-100/probe/wheel-probe-signed.apk')).decode());q.adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity');q.ui.wait('Home, Warzone')
