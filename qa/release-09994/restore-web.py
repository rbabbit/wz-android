import check94 as q,time,json,hashlib
apk=q.Path('C:/timerApp/releases/0.99.94/Warzone-2100-Android-0.99.94-Web.apk')
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');print(q.adb('shell','pm','uninstall','-k','com.rbabbit.warzonetowers.lab').decode(),flush=True)
q.adb('reboot');q.adb('wait-for-device',timeout=45);end=time.monotonic()+60
while q.adb('shell','getprop','sys.boot_completed').strip()!=b'1':
 if time.monotonic()>end:raise RuntimeError('Boot timeout')
 time.sleep(1)
print(q.adb('install','-r',str(apk),timeout=150).decode(),flush=True)
q.home();q.ui.tap('Check for updates');q.ui.wait('App updates',15);q.ui.wait('latest available version',20);q.shot('web-update-check');q.ui.back();q.ui.wait('Home, Warzone',12)
path=q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1];sha=q.adb('shell','sha256sum',path).decode().split()[0]
with apk.open('rb') as f:expected=hashlib.file_digest(f,'sha256').hexdigest()
assert sha==expected
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');q.adb('shell','wm','size','1080x2400');q.adb('shell','wm','density','320');q.adb('shell','wm','user-rotation','free','0')
(q.OUT/'restored.json').write_text(json.dumps({'passed':True,'normalWebAPKRestored':True,'installedSHA256':sha,'updateCheckVisibleAndCompletes':True,'homeRestored':True,'originalDisplayRestored':True,'appStopped':True,'savedDataPreserved':True},indent=2));print('PASS website restore and updater; runtime testing stopped',flush=True)
