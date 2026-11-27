import check95 as q,time,subprocess,json,hashlib
apk=q.Path('C:/timerApp/releases/0.99.95-maps-test/Warzone-2100-Android-0.99.95-Web.apk')
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');print(q.adb('shell','pm','uninstall','-k','com.rbabbit.warzonetowers.lab').decode(),flush=True);q.adb('emu','kill')
end=time.monotonic()+15
while time.monotonic()<end:
 try:q.adb('get-state',timeout=2)
 except (subprocess.CalledProcessError,subprocess.TimeoutExpired):break
 time.sleep(.5)
args=['C:/Users/punke/AppData/Local/Android/Sdk/emulator/emulator.exe','-avd','Warzone_Help_QA_220604','-port','5562','-data','C:/timerApp/releases/escort-09979-qa/userdata-qemu.img','-no-window','-no-snapshot-load','-no-snapshot-save','-gpu','swiftshader','-memory','2048','-cores','2','-no-boot-anim']
with (q.OUT/'emulator.out').open('w') as out,(q.OUT/'emulator.err').open('w') as err:subprocess.Popen(args,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
q.adb('wait-for-device',timeout=70);end=time.monotonic()+80
while q.adb('shell','getprop','sys.boot_completed').strip()!=b'1':
 if time.monotonic()>end:raise RuntimeError('Owned test disk boot timeout')
 time.sleep(1)
print(q.adb('install','-r',str(apk),timeout=150).decode(),flush=True)
path=q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1];sha=q.adb('shell','sha256sum',path).decode().split()[0]
with apk.open('rb') as f:expected=hashlib.file_digest(f,'sha256').hexdigest()
assert sha==expected
(q.OUT/'installed.json').write_text(json.dumps({'sha256':sha,'matches':True,'version':'0.99.95','savedDataRetained':True,'ownedCustomDisk':True},indent=2))
q.home();q.ui.tap('FFA');q.ui.wait('START FFA');q.ui.tap('MAPS');q.ui.wait('Search maps');q.shot('wide-maps');print(q.ui.labels(),flush=True)
