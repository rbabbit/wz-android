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

def capture(name,subpage=True):
 t=tree();known={'CAMPAIGN','QUICK GAME','MAZE ESCORT','SELECT MISSION','TOWERS','SURVIVAL','REWARDS','SAVED GAMES','FFA SAVES','CAMPAIGN SAVES','CHALLENGE SAVES','SURVIVAL SAVES','FFA','CHALLENGE','SELECT GAME MAP','MULTIPLAYER','FIELD GUIDE','GAME HUB','ABOUT & LICENCES','PLAY GAMES'}
 scenes=[n for n in t.iter('node') if n.get('class')=='android.view.ViewGroup' and n.get('content-desc') in known]
 if subpage:
  assert scenes,'No active scene for '+name
  forbidden={'guide','hub','about','check for updates','back','back to towers'}
  assert not [n.get('text') for n in scenes[-1].iter('node') if n.get('class','').endswith('Button') and n.get('text','').strip().lower() in forbidden],name
 (out/('sweep-'+name+'.xml')).write_bytes(ET.tostring(t));(out/('sweep-'+name+'.png')).write_bytes(adb('exec-out','screencap','-p'));print('sweep-'+name,flush=True)
def back_home():
 for _ in range(4):
  ui.back()
  t=tree()
  if any('Home, Warzone' in n.get('content-desc','') for n in t.iter('node')) and not any(n.get('class')=='android.view.ViewGroup' and n.get('content-desc') in {'FIELD GUIDE','GAME HUB','ABOUT & LICENCES'} for n in t.iter('node')):return
 home()
def main():
 home()
 for label,expected,name in [('Campaign','NEW CAMPAIGN','campaign'),('Quick Game','levels completed','quick'),('Maze Escort','THE RECOVERED KEY','maze'),('Multiplayer','Player name','multiplayer'),('Guide','Research families','guide'),('Hub','MATCHES','hub'),('About','Bundled licences','about')]:
  ui.tap(label);ui.wait(expected);capture(name)
  if label=='Maze Escort':ui.tap('SELECT MISSION');ui.wait('START MISSION');capture('maze-missions');ui.back()
  ui.back();home()
 record('Main pages','Campaign/Quick/Maze/mission list/Multiplayer/Guide/Hub/About opened, captured and returned on exact candidate3')
 ui.tap('Towers');ui.wait('PLAY SURVIVAL');capture('towers');ui.tap('Play Survival',True);ui.wait('60 waves');capture('survival');ui.back();ui.tap('Rewards',True);ui.wait('Defences')
 for category,item in [('Defences','Gauss Cannon Hardpoint'),('Artillery','EMP Mortar Pit'),('Support','Wide Spectrum Sensor Tower'),('Fortresses','Cannon Fortress')]:ui.tap(category);ui.wait(item);capture('rewards-'+category.lower())
 ui.back();ui.tap('Open saved games on this phone');ui.wait('Saved on this phone');capture('saves');ui.back();ui.back();home();record('Towers nested','Survival, all four Rewards categories and retained Saves; Android Back returns')
 ui.tap('FFA');ui.wait('START FFA');capture('ffa');ui.tap('Open single-player Challenge maps');ui.wait('PLAY CHALLENGE');capture('challenge');ui.back();ui.tap('Select Game Map and bots');ui.wait('Search maps');capture('maps');ui.tap('Search maps by name or author');adb('shell','input','text','maze');ui.back();capture('maps-keyboard-return');ui.back();ui.wait('START FFA');ui.tap('Open FFA saved games on this phone');ui.wait('Saved on this phone');capture('empty-ffa-saves');ui.back();ui.back();home();record('FFA nested','Challenge, Maps/search/keyboard return and full-width empty Saves; Android Back returns')
 ui.tap('Settings');ui.wait('Music on');capture('settings',False);ui.tap('Play Games');ui.wait('PLAY GAMES');capture('play-games');ui.back();home();ui.tap('Check for updates');ui.wait('Check again',seconds=20);capture('updates',False);ui.tap('Check again');ui.wait('Check again',seconds=20);ui.tap('Close');home();capture('home',False);record('Auxiliary paths','Settings, Play Games and readable update result/recheck/Close; Home restored')

try:main()
except Exception:
 traceback.print_exc()
 try:shot('sweep-failure')
 except Exception:pass
 raise
finally:
 # Always return original owned-emulator display configuration, even on a failed fixture.
 for args in [('shell','wm','size','1080x2400'),('shell','wm','density','320'),('shell','wm','user-rotation','free','0')]:
  try:raw_adb(*args,timeout=12)
  except Exception as e:print('Restore error',repr(e),flush=True)
 elapsed=time.monotonic()-start;budget['stages'].append({'name':'exact-candidate3-complete-relevant-menu-sweep','seconds':elapsed});budget['usedSeconds']=used+elapsed;(out/'test-budget.json').write_text(json.dumps(budget,indent=2));(out/'final-menu-sweep.json').write_text(json.dumps(results,indent=2));print('Total test seconds',used+elapsed,flush=True)
