import json,pathlib,subprocess
q=pathlib.Path(__file__).resolve().parent;b=json.loads((q/'BUILD-r16.json').read_text())
adb=['C:/Users/punke/AppData/Local/Android/Sdk/platform-tools/adb.exe','-s','emulator-5562']
p=subprocess.check_output(adb+['shell','pm','path','com.rbabbit.warzonetowers.lab'],text=True).strip().removeprefix('package:')
assert p.startswith('/data/app/')
sha=subprocess.check_output(adb+['shell','sha256sum',p],text=True).split()[0];assert sha==b['sha256']
(q/'INSTALLED.json').write_text(json.dumps({'sha256':sha,'candidate':b['candidate'],'device':'emulator-5562','versionCode':b['versionCode']},indent=2))
print('Installed APK SHA matches delivery candidate',sha)
