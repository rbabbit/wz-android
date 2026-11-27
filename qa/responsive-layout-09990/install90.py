import sys,time,json,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));import ui90 as q
apk=q.ROOT/'app/build/outputs/apk/release/app-release.apk'
size,density,width,height=('1536x2048',240,2048,1536) if len(sys.argv)>1 and sys.argv[1]=='tablet' else ('1080x2400',440,2400,1080)
try:
 q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
 q.adb('shell','wm','size',size);q.adb('shell','wm','density',str(density))
 # Same signing certificate was verified before using the keep-data replacement.
 print(q.adb('shell','pm','uninstall','-k','com.rbabbit.warzonetowers.lab').decode(),flush=True)
 # Cold boot releases deleted-but-open package mappings in this retained emulator.
 q.adb('reboot');q.adb('wait-for-device',timeout=45)
 bootEnd=time.monotonic()+60
 while q.adb('shell','getprop','sys.boot_completed').strip()!=b'1':
  if time.monotonic()>bootEnd:raise RuntimeError('Owned emulator did not finish booting')
  time.sleep(1)
 print(q.adb('install','-r',str(apk),timeout=180).decode(),flush=True)
 q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
 try:q.profile(size,density,width,height)
 except RuntimeError:
  t=q.tree()
  if not any('System UI' in n.get('text','') and 'responding' in n.get('text','') for n in t.iter('node')):raise
  q.shot('system-ui-cold-boot-fixture');q.ui.tap('Close app');q.ui.wait('Home, Warzone 2100 version',seconds=25)
  q.profile(size,density,width,height)
 q.shot('delivery-phone-home')
finally:
 elapsed=time.monotonic()-q.START;q.budget['stages'].append({'name':'same-signer keep-data delivery install','seconds':elapsed});q.budget['usedSeconds']=q.used+elapsed;q.budgetPath.write_text(json.dumps(q.budget,indent=2))
