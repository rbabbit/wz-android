import sys,time,json,datetime,re,traceback
from pathlib import Path
root=Path.cwd();out=root/'qa/menu-fixes-09989';sys.path.insert(0,str(root/'qa/war-table-09985'));import ui
ui.OUT=out
start=time.monotonic();budget=json.loads((out/'test-budget.json').read_text());used=sum(s['seconds'] for s in budget['stages']);results=[]
original_adb=ui.adb
# Reserve 45 seconds for restoring the original display configuration.
def adb(*args,**kw):
 if used+time.monotonic()-start>855:raise RuntimeError('15-minute test reserve reached')
 return original_adb(*args,**kw)
ui.adb=adb

def record(name,detail):
 results.append({'check':name,'observed':detail});print(name,detail,flush=True)
def home():ui.wait('Home, Warzone 2100 version 0.99.89')
def back_home(maximum=4):
 for _ in range(maximum):
  if any('Home, Warzone' in b for a,b,c in ui.labels()):return
  ui.back()
 home()
def capture(name,subpage=True):
 tree=ui.tree();labels=ui.labels(tree)
 if subpage:
  banned={'guide','hub','about','check for updates','back','back to towers'}
  bad=[(a,b) for a,b,c in labels if a.strip().lower() in banned and any(n.get('text','')==a and n.get('class','').endswith('Button') for n in tree.iter('node'))]
  assert not bad,(name,bad)
 (out/(name+'.xml')).write_bytes(__import__('xml.etree.ElementTree',fromlist=['ElementTree']).tostring(tree));(out/(name+'.png')).write_bytes(ui.adb('exec-out','screencap','-p'))
 print('Captured',name,flush=True)
 return labels
def open_page(label,expected,name):
 home();ui.tap(label);ui.wait(expected);capture(name);record(name,'content visible; repeated header/footer and Back controls absent')
def profile(size,density):
 ui.adb('shell','wm','user-rotation','lock','1');ui.adb('shell','wm','size',size);ui.adb('shell','wm','density',str(density))

def main():
 home();ui.tap('Check for updates');ui.wait('Check again',seconds=20);capture('delivery-updates',False);ui.tap('Check again');ui.wait('Check again',seconds=20);capture('delivery-updates-recheck',False);ui.tap('Close');home();ui.tap('Check for updates');ui.wait('Check again',seconds=20);ui.tap('Close');record('Updates','result, recheck, close and reopen observed')
 open_page('Towers','PLAY SURVIVAL','delivery-towers');ui.tap('Rewards',True);ui.wait('Defences');capture('delivery-rewards')
 for cycle in range(2):
  for category,item in [('Defences','Gauss Cannon Hardpoint'),('Artillery','EMP Mortar Pit'),('Support','Wide Spectrum Sensor Tower'),('Fortresses','Cannon Fortress')]:
   ui.tap(category);ui.wait(item)
   if cycle==0:capture('delivery-rewards-'+category.lower())
   assert ui.adb('shell','pidof','com.rbabbit.warzonetowers.lab').strip()
 ui.tap('Defences');ui.tap('Gauss Cannon Emplacement');ui.wait('Gauss Cannon Emplacement');capture('delivery-rewards-selected');record('Rewards','all four categories switched twice without crash; Defences row selection observed; no purchases')
 ui.back();ui.wait('PLAY SURVIVAL');ui.tap('Open saved games on this phone');ui.wait('Saved on this phone');capture('delivery-saves-retained');ui.back();ui.tap('Play Survival',True);ui.wait('60 waves');capture('delivery-survival');ui.back();ui.back();home()
 for label,expected,name in [('Campaign','NEW CAMPAIGN','campaign'),('Quick Game','levels completed','quick-game'),('Maze Escort','THE RECOVERED KEY','maze')]:
  open_page(label,expected,'delivery-'+name)
  if label=='Maze Escort':
   ui.tap('SELECT MISSION');ui.wait('START MISSION');capture('delivery-maze-missions');ui.back()
  ui.back();home()
 open_page('FFA','START FFA','delivery-ffa');ui.tap('Open FFA saved games on this phone');ui.wait('Saved on this phone');capture('delivery-empty-ffa-saves');ui.back()
 ui.tap('Open single-player Challenge maps');ui.wait('PLAY CHALLENGE');capture('delivery-challenge');ui.back();ui.wait('START FFA')
 ui.tap('Select Game Map and bots');ui.wait('Search maps');capture('delivery-maps');ui.tap('Search maps');ui.adb('shell','input','text','maze');capture('delivery-maps-keyboard');ui.back();ui.back();ui.wait('START FFA');ui.back();home();record('Maps','search keyboard dismissed, system Back restored FFA then Home')
 open_page('Multiplayer','Player name','delivery-multiplayer');ui.back();home()
 open_page('Guide','Research families','delivery-guide');ui.tap('GETTING STARTED');ui.wait('First');capture('delivery-guide-chapter');back_home()
 open_page('Hub','MATCHES','delivery-hub');ui.tap('RANKINGS');ui.wait('RANKINGS');capture('delivery-hub-rankings');back_home()
 open_page('About','Bundled licences','delivery-about');ui.tap('Bundled licences');capture('delivery-about-catalogue');back_home()
 home();ui.tap('Settings');ui.wait('Music on');capture('delivery-settings',False);ui.tap('Play Games');ui.wait('PLAY GAMES');capture('delivery-play-games');ui.back();home()
 record('Phone journey','main/nested pages and Android Back returns observed')
 profile('720x1280',320);home();ui.tap('Towers');ui.wait('PLAY SURVIVAL');capture('compact-towers');ui.back();home();ui.tap('Quick Game');ui.wait('PLAY LEVEL 1');capture('compact-quick-game');ui.back();home();ui.tap('Maze Escort');ui.wait('THE RECOVERED KEY');capture('compact-maze');ui.back();home()
 profile('1536x2048',240);home();ui.tap('Towers');ui.wait('PLAY SURVIVAL');capture('tablet-towers');ui.back();home();ui.tap('Guide');ui.wait('Research families');capture('tablet-guide');back_home();record('Responsive layout','compact phone and 4:3 tablet captures')
finally_dummy=None
try:main()
except Exception:
 traceback.print_exc()
 try:capture('failure',False)
 except Exception:pass
 raise
finally:
 original_adb('shell','wm','size','1080x2400');original_adb('shell','wm','density','320');original_adb('shell','wm','user-rotation','free','0')
 elapsed=time.monotonic()-start;budget['stages'].append({'name':'delivery-focused-checks','seconds':elapsed});budget['usedSeconds']=used+elapsed
 (out/'test-budget.json').write_text(json.dumps(budget,indent=2));(out/'checks.json').write_text(json.dumps(results,indent=2));print('Total test seconds',used+elapsed,flush=True)
