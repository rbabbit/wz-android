import check92 as q,time,hashlib,json
apk=q.ROOT/'app/build/outputs/apk/release/app-release.apk'
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
print(q.adb('shell','pm','uninstall','-k','com.rbabbit.warzonetowers.lab').decode(),flush=True)
q.adb('reboot');q.adb('wait-for-device',timeout=45)
end=time.monotonic()+60
while q.adb('shell','getprop','sys.boot_completed').strip()!=b'1':
 if time.monotonic()>end:raise RuntimeError('boot timeout')
 time.sleep(1)
print(q.adb('install','-r',str(apk),timeout=180).decode(),flush=True)
q.home()
t=q.ui.tree()
if any('System UI' in n.get('text','') and 'responding' in n.get('text','') for n in t.iter('node')):q.ui.tap('Close app');q.ui.wait('Home, Warzone',25)
q.shot('installed-home')
path=q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1]
actual=q.adb('shell','sha256sum',path).decode().split()[0];expected=hashlib.file_digest(apk.open('rb'),'sha256').hexdigest();assert actual==expected
(q.OUT/'installed.json').write_text(json.dumps({'sha256':actual,'matches':True,'version':'0.99.92'}));print('Exact APK verified',flush=True)
