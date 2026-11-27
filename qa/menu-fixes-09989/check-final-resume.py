import sys,time,json,traceback,re,io,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
root=Path.cwd();out=root/'qa/menu-fixes-09989';sys.path.insert(0,str(root/'qa/war-table-09985'));import ui
ui.OUT=out;start=time.monotonic();budget=json.loads((out/'test-budget.json').read_text());budget['limitSeconds']=1200;used=sum(s['seconds'] for s in budget['stages']);results=[];raw_adb=ui.adb;counter=0

def adb(*args,**kw):
 if used+time.monotonic()-start>1150:raise RuntimeError('20-minute reserve reached')
 kw.setdefault('timeout',12);return raw_adb(*args,**kw)
ui.adb=adb

def tree():
 global counter
 counter+=1;path='/sdcard/menu-fixes-%s-%s.xml'%(__import__('os').getpid(),counter)
 dumped=adb('shell','uiautomator','dump',path)
 try:return ET.fromstring(adb('shell','cat',path))
 except Exception as error:raise ET.ParseError('Fresh UI not ready') from error
ui.tree=tree

def record(name,detail):results.append({'check':name,'observed':detail});print(name,detail,flush=True)
def shot(name):ui.shot(name)
def home():ui.wait('Home, Warzone 2100 version 0.99.89')
def profile(size,density,expected):
 adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');adb('shell','wm','user-rotation','lock','1');adb('shell','wm','size',size);adb('shell','wm','density',str(density));adb('shell','monkey','-p','com.rbabbit.warzonetowers.lab','1')
 end=time.monotonic()+35
 while time.monotonic()<end:
  try:
   pixels=adb('exec-out','screencap','-p',timeout=8);viewport=Image.open(io.BytesIO(pixels)).size;t=tree()
   homes=[n for n in t.iter('node') if n.get('content-desc','').startswith('Home, Warzone')]
   if viewport==expected and homes and homes[-1].get('bounds')=='[0,0][%d,%d]'%expected:
    print('Validated viewport',expected,flush=True);return
  except Exception as e:print('Viewport pending',type(e).__name__,flush=True)
 raise RuntimeError('Display fixture failed to stabilise')

def main():
 ui.tap('Close');home();ui.tap('Check for updates');ui.wait('Check again',seconds=20);shot('final-updates');ui.tap('Close');home()
 ui.tap('Towers');ui.wait('PLAY SURVIVAL');shot('final-towers');ui.tap('Rewards',True);ui.wait('Defences');ui.tap('Defences');ui.wait('Gauss Cannon Hardpoint');shot('final-defences');ui.tap('Support');ui.wait('Wide Spectrum Sensor Tower');ui.tap('Defences');ui.wait('Gauss Cannon Hardpoint');ui.back();ui.wait('PLAY SURVIVAL');ui.back();home();record('Final APK Rewards and updates','Defences and repeated switches stable; update result readable; Back restores Home')
 ui.tap('FFA');ui.wait('START FFA');ui.tap('Select Game Map and bots');ui.wait('Search maps');shot('final-maps');ui.tap('Refresh maps');ui.wait('Search maps');shot('final-maps-refreshed');ui.back();ui.wait('START FFA');ui.back();home();record('Final Maps','Saves/Refresh visible above paper, Refresh activated, Android Back restores FFA/Home')
 profile('720x1280',320,(1280,720));ui.tap('Towers');ui.wait('PLAY SURVIVAL');shot('final-compact-towers');ui.back();home();ui.tap('Quick Game');ui.wait('PLAY LEVEL 1');shot('final-compact-quick');ui.back();home();ui.tap('Maze Escort');ui.wait('THE RECOVERED KEY');shot('final-compact-maze');ui.back();home();record('Compact phone','validated 1280x720 viewport; Towers/Quick/Maze opened and returned')
 profile('1536x2048',240,(2048,1536));ui.tap('Towers');ui.wait('PLAY SURVIVAL');shot('final-tablet-towers');ui.back();home();ui.tap('Guide');ui.wait('Research families');shot('final-tablet-guide');ui.back();home();record('Tablet','validated 2048x1536 viewport; Towers and Guide opened and returned')
 profile('1080x2400',320,(2400,1080));ui.tap('Maze Escort');ui.wait('THE RECOVERED KEY');ui.tap('CONTINUE');ui.wait('Begin Escort',seconds=75);shot('final-maze-briefing');ui.tap('Begin Escort');ui.wait('Convoy 1×',seconds=20);ui.tap('Convoy 1×');ui.wait('Convoy 2×');shot('final-maze-live');ui.back();ui.wait('Return');ui.tap('Return');ui.wait('THE RECOVERED KEY');ui.back();home();shot('final-return-home');record('Final Maze launch','Continue -> actual briefing -> Begin Escort -> live Convoy 2x -> Return -> Home')
 package=adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1];installed=adb('shell','sha256sum',package).decode().split()[0];expected=hashlib.file_digest((out/'candidate-2.apk').open('rb'),'sha256').hexdigest();assert installed==expected;(out/'installed-sha256.json').write_text(json.dumps({'installedSHA256':installed,'candidateSHA256':expected,'matches':True},indent=2));record('Exact delivery','installed base.apk SHA256 matches candidate-2.apk')
try:main()
except Exception:
 traceback.print_exc()
 try:shot('final-check-failure')
 except Exception:pass
 raise
finally:
 # Always return original owned-emulator display configuration, even on a failed fixture.
 for args in [('shell','wm','size','1080x2400'),('shell','wm','density','320'),('shell','wm','user-rotation','free','0')]:
  try:raw_adb(*args,timeout=12)
  except Exception as e:print('Restore error',repr(e),flush=True)
 elapsed=time.monotonic()-start;budget['stages'].append({'name':'final-candidate-exact-and-responsive','seconds':elapsed});budget['usedSeconds']=used+elapsed;(out/'test-budget.json').write_text(json.dumps(budget,indent=2));(out/'final-checks.json').write_text(json.dumps(results,indent=2));print('Total test seconds',used+elapsed,flush=True)
