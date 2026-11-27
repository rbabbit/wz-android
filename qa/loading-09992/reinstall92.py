import check92 as q,hashlib,json
q.ui.tap('Close app');q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
apk=q.ROOT/'app/build/outputs/apk/release/app-release.apk'
print(q.adb('install','-r',str(apk),timeout=180).decode(),flush=True)
q.home();q.shot('installed-home')
path=q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1]
actual=q.adb('shell','sha256sum',path).decode().split()[0];expected=hashlib.file_digest(apk.open('rb'),'sha256').hexdigest();assert actual==expected
(q.OUT/'installed.json').write_text(json.dumps({'sha256':actual,'matches':True,'version':'0.99.92'}));print('Exact delivery APK verified',flush=True)
