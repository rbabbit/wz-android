import sys,time,json,hashlib,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));import ui90 as q
ui=q.ui;results=[];q.RESERVE=15
def main():
 q.profile('1536x2048',240,2048,1536);ui.tap('Guide');ui.wait('Research families');q.shot('delivery-tablet-guide')
 ui.back();q.back_home()
 # Reuse the original working native-game density. High-density Android
 # accessibility bounds did not match the transformed briefing's visible bounds.
 q.profile('1080x2400',320,2400,1080);ui.tap('Maze Escort');ui.wait('THE RECOVERED KEY');ui.tap('CONTINUE');ui.wait('Begin Escort',seconds=70);q.shot('delivery-maze-briefing')
 ui.tap('Begin Escort');ui.wait('Convoy 1×',seconds=20);ui.tap('Convoy 1×');ui.wait('Convoy 2×');q.shot('delivery-maze-live')
 ui.back();ui.wait('Return');ui.tap('Return');ui.wait('THE RECOVERED KEY');ui.back();q.back_home();q.shot('delivery-game-return-home')
 package=q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1];actual=q.adb('shell','sha256sum',package).decode().split()[0];expected=hashlib.file_digest((q.ROOT/'app/build/outputs/apk/release/app-release.apk').open('rb'),'sha256').hexdigest();assert actual==expected
 (q.OUT/'installed-sha256.json').write_text(json.dumps({'installedSHA256':actual,'buildSHA256':expected,'matches':True},indent=2))
 results.extend(['Final Guide contrast captured on tablet','Native Maze briefing -> Begin Escort -> Convoy2x -> Return -> Home','Installed APK SHA256 matches delivery build']);print('\n'.join(results),flush=True)
try:main()
except Exception:
 traceback.print_exc()
 try:q.shot('final-check-failure')
 except Exception:pass
 raise
finally:
 for args in [('shell','wm','size','1080x2400'),('shell','wm','density','320'),('shell','settings','put','system','font_scale','1.0'),('shell','wm','user-rotation','free','0')]:
  try:q.raw_adb(*args,timeout=15)
  except Exception as e:print('Restore error',repr(e),flush=True)
 elapsed=time.monotonic()-q.START;q.budget['stages'].append({'name':'Final Guide contrast and native-game delivery check','seconds':elapsed});q.budget['usedSeconds']=q.used+elapsed;q.budgetPath.write_text(json.dumps(q.budget,indent=2));(q.OUT/'checks-final.json').write_text(json.dumps(results,indent=2));print('Testing seconds',q.used+elapsed,flush=True)
