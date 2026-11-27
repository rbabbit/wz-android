import sys,time,json,traceback,re,io,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
root=Path.cwd();out=root/'qa/menu-fixes-09989';sys.path.insert(0,str(root/'qa/war-table-09985'));import ui
ui.OUT=out;start=time.monotonic();budget=json.loads((out/'test-budget.json').read_text());budget['limitSeconds']=1800;used=sum(s['seconds'] for s in budget['stages']);results=[];raw_adb=ui.adb;counter=0

def adb(*args,**kw):
 if used+time.monotonic()-start>budget['limitSeconds']-45:raise RuntimeError('30-minute reserve reached')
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
def profile(size,density,expected,rotation='1'):
 adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');adb('shell','wm','user-rotation','lock',rotation);adb('shell','wm','size',size);adb('shell','wm','density',str(density));adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity')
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
 adb('shell','input','keyevent','82')
 profile('1536x2048',240,(2048,1536));ui.tap('Towers');ui.wait('PLAY SURVIVAL');shot('software-tablet-towers');ui.back();home();ui.tap('Guide');ui.wait('Research families');shot('software-tablet-guide');ui.back();home();record('Tablet','actual2048x1536 viewport, Towers/Guide and Android Back; software renderer after host hang')
 profile('720x1280',320,(1280,720));ui.tap('Towers');ui.wait('PLAY SURVIVAL');shot('software-compact-towers');ui.back();home();ui.tap('Maze Escort');ui.wait('THE RECOVERED KEY');adb('shell','input','swipe','1040','620','1040','165','300');ui.wait('SELECT MISSION');shot('software-compact-maze-actions');ui.back();home();record('Compact','actual1280x720 viewport, full Play and reachable Maze actions')
 profile('1080x2400',320,(2400,1080));ui.tap('Towers');ui.wait('PLAY SURVIVAL');ui.tap('Open saved games on this phone');ui.wait('Saved on this phone');shot('software-retained-saves');ui.back();ui.back();home();record('Preserved saves','existing Greenhaven save rows retained after owned-emulator cold boot')
 ui.tap('Maze Escort');ui.wait('THE RECOVERED KEY');ui.tap('CONTINUE');ui.wait('Begin Escort',seconds=70);shot('software-maze-briefing');ui.tap('Begin Escort');ui.wait('Convoy 1×',seconds=20);ui.tap('Convoy 1×');ui.wait('Convoy 2×');shot('software-maze-live');ui.back();ui.wait('Return');ui.tap('Return');ui.wait('THE RECOVERED KEY');ui.back();home();shot('software-return-home');record('Final Maze gameplay','Continue -> real briefing -> Begin Escort -> live Convoy2x -> Return -> Home')
 package=adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1];installed=adb('shell','sha256sum',package).decode().split()[0];expected=hashlib.file_digest((out/'candidate-3.apk').open('rb'),'sha256').hexdigest();assert installed==expected;(out/'installed-sha256.json').write_text(json.dumps({'installedSHA256':installed,'candidateSHA256':expected,'matches':True},indent=2));record('Exact delivery','installed SHA256 matches candidate3')

try:main()
except Exception:
 traceback.print_exc()
 try:shot('software-check-failure')
 except Exception:pass
 raise
finally:
 # Always return original owned-emulator display configuration, even on a failed fixture.
 for args in [('shell','wm','size','1080x2400'),('shell','wm','density','320'),('shell','wm','user-rotation','free','0')]:
  try:raw_adb(*args,timeout=12)
  except Exception as e:print('Restore error',repr(e),flush=True)
 elapsed=time.monotonic()-start;budget['stages'].append({'name':'software-recovery-tablet-compact-native-delivery','seconds':elapsed});budget['usedSeconds']=used+elapsed;(out/'test-budget.json').write_text(json.dumps(budget,indent=2));(out/'software-checks.json').write_text(json.dumps(results,indent=2));print('Total test seconds',used+elapsed,flush=True)
