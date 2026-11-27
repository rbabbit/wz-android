import check95 as q,time,subprocess,json,hashlib
apk=q.Path('C:/timerApp/releases/0.99.95-maps-test/Warzone-2100-Android-0.99.95-Web-2.apk')
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');print(q.adb('shell','pm','uninstall','-k','com.rbabbit.warzonetowers.lab').decode(),flush=True)
blocks,blockSize=map(int,q.adb('shell','stat','-f','-c','%a %S','/data').decode().split());print('Free after keep-data removal',blocks*blockSize,flush=True)
assert blocks*blockSize>1_700_000_000,'Need cold boot to release package mappings; do not clear saves'
print(q.adb('install','-r',str(apk),timeout=150).decode(),flush=True)
path=q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1];sha=q.adb('shell','sha256sum',path).decode().split()[0]
with apk.open('rb') as f:expected=hashlib.file_digest(f,'sha256').hexdigest()
assert sha==expected
(q.OUT/'installed.json').write_text(json.dumps({'sha256':sha,'matches':True,'version':'0.99.95','savedDataRetained':True,'ownedCustomDisk':True},indent=2))
q.home();q.ui.tap('FFA');q.ui.wait('START FFA');q.ui.tap('MAPS');q.ui.wait('Search maps');q.shot('wide-final');print('Final candidate installed and Maps opened',flush=True)
