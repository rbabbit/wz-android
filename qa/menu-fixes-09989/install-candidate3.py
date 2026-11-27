import sys,time,json,subprocess
from pathlib import Path
root=Path.cwd();out=root/'qa/menu-fixes-09989';sys.path.insert(0,str(root/'qa/war-table-09985'));import ui
ui.OUT=out;start=time.monotonic();__import__('shutil').copyfile(root/'app/build/outputs/apk/release/app-release.apk',out/'candidate-3.apk');budget=json.loads((out/'test-budget.json').read_text())
try:
 logs=ui.adb('logcat','-d','-t','250').decode(errors='replace');(out/'install-failure-log.txt').write_text(logs)
 print('\n'.join(line for line in logs.splitlines() if any(s in line for s in ['INSTALL_FAILED','insufficient','Failed','free','PackageInstaller','Storage'])),flush=True)
 original=ui.adb('shell','dumpsys','package','com.rbabbit.warzonetowers.lab').decode(errors='replace');(out/'package-before-final.txt').write_text(original)
 print(ui.adb('shell','pm','uninstall','-k','com.rbabbit.warzonetowers.lab').decode(),flush=True)
 try:print(ui.adb('install','-r',str(out/'candidate-3.apk'),timeout=120).decode(),flush=True)
 except Exception:
  print('Restoring .88 fallback with retained data',flush=True);print(ui.adb('install','-r','C:/Users/punke/Downloads/Warzone-2100-Android-0.99.88-All-Screens-Test.apk',timeout=120).decode(),flush=True);raise
 ui.adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity');ui.wait('Home, Warzone 2100 version 0.99.89',seconds=25);ui.shot('final-home')
 (out/'package-after-final.txt').write_bytes(ui.adb('shell','dumpsys','package','com.rbabbit.warzonetowers.lab'))
 print('Same-signer keep-data reinstall completed',flush=True)
finally:
 budget['stages'].append({'name':'candidate3-install','seconds':time.monotonic()-start});(out/'test-budget.json').write_text(json.dumps(budget,indent=2))
