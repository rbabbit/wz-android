import check93 as q,time,hashlib,json
apk=q.ROOT/'app/build/outputs/apk/release/app-release.apk'
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');print(q.adb('shell','pm','uninstall','-k','com.rbabbit.warzonetowers.lab').decode(),flush=True)
q.adb('reboot');q.adb('wait-for-device',timeout=45)
end=time.monotonic()+60
while q.adb('shell','getprop','sys.boot_completed').strip()!=b'1':
 if time.monotonic()>end:raise RuntimeError('boot timeout')
 time.sleep(1)
try: print(q.adb('install','-r',str(apk),timeout=180).decode(),flush=True)
except Exception as e:print(getattr(e,'stdout',b''),getattr(e,'stderr',b''),flush=True);raise
q.home();q.shot('installed-home')
path=q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1];actual=q.adb('shell','sha256sum',path).decode().split()[0]
with apk.open('rb') as f:expected=hashlib.file_digest(f,'sha256').hexdigest()
assert actual==expected
(q.OUT/'installed.json').write_text(json.dumps({'sha256':actual,'matches':True,'version':'0.99.93'}));print('Exact delivery APK hash verified',flush=True)
