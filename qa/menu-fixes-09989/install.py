import sys,time,json,shutil,datetime,subprocess,hashlib,zipfile
from pathlib import Path
root=Path.cwd();out=root/'qa/menu-fixes-09989';sys.path.insert(0,str(root/'qa/war-table-09985'));import ui
ui.OUT=out
start=time.monotonic();budget=json.loads((out/'test-budget.json').read_text())
try:
 apk=out/'candidate-1.apk';shutil.copyfile(root/'app/build/outputs/apk/release/app-release.apk',apk)
 signer=Path(ui.ADB).parents[1]/'build-tools/36.0.0/apksigner.bat'
 env=__import__('os').environ.copy();env['JAVA_HOME']=r'C:\Program Files\Android\Android Studio\jbr'
 for p,n in [(apk,'candidate-signature.txt'),(Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.88-All-Screens-Test.apk'),'baseline-signature.txt')]:
  r=subprocess.run([str(signer),'verify','--print-certs',str(p)],env=env,capture_output=True,check=True);(out/n).write_bytes(r.stdout)
 a=(out/'candidate-signature.txt').read_text();b=(out/'baseline-signature.txt').read_text();assert a==b,'APK signer changed'
 print('Signatures match',flush=True)
 print(ui.adb('shell','df','-k','/data').decode(),flush=True)
 print(ui.adb('install','-r',str(apk),timeout=120).decode(),flush=True)
 ui.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');ui.adb('shell','monkey','-p','com.rbabbit.warzonetowers.lab','1')
 ui.wait('Home, Warzone 2100 version 0.99.89',seconds=25);ui.shot('delivery-home')
 print('Installed release .89',flush=True)
finally:
 budget['stages'].append({'name':'install','seconds':time.monotonic()-start});(out/'test-budget.json').write_text(json.dumps(budget,indent=2))
