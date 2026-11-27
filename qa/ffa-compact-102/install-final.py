import ui102 as q,hashlib,json,shutil
from pathlib import Path
p=Path('C:/timerApp/releases/0.99.102-compact-ffa');p.mkdir(exist_ok=True)
apk=p/'Warzone-2100-Android-0.99.102-Compact-FFA-Test-2.apk';assert not apk.exists();shutil.copyfile('app/build/outputs/apk/release/app-release.apk',apk)
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');q.adb('shell','pm','uninstall','-k','com.rbabbit.warzonetowers.lab');print(q.adb('install','-r',str(apk),timeout=120).decode())
remote=q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1];actual=q.adb('shell','sha256sum',remote).decode().split()[0]
with apk.open('rb') as f:assert actual==hashlib.file_digest(f,'sha256').hexdigest()
(q.Q/'installed-final.json').write_text(json.dumps({'apk':str(apk),'sha256':actual,'installedMatches':True},indent=2))
q.adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity');q.ui.wait('Home, Warzone',20);q.ui.tap('FFA');q.ui.wait('ORIGINAL MAPS',20)
q.ui.shot('delivery-final-initial')
print(q.ui.labels()[-12:])
