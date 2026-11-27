import sys,json,time,re,hashlib,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));import ui90 as q
ui=q.ui;results=[]
def record(name,detail):
 results.append({'check':name,'observed':detail});print(name+': '+detail,flush=True)
def page(label,ready,name):
 q.back_home();ui.tap(label);ui.wait(ready);q.shot('delivery-'+name)
 t=q.tree()
 # The uncompressed Android dump includes covered underlying views. Check the
 # active page's subtree; screenshots separately establish actual visibility.
 scenes=[n for n in t.iter('node') if n.get('class')=='android.view.ViewGroup' and n.get('content-desc') in {'CAMPAIGN','QUICK GAME','MAZE ESCORT','TOWERS','SURVIVAL','FFA','CHALLENGE','FIELD GUIDE','GAME HUB','ABOUT & LICENCES','MULTIPLAYER'}]
 assert scenes,'Active page missing: '+name
 assert not any(n.get('text') in {'Guide','Hub','About','Check for updates'} for n in scenes[-1].iter('node')),'Home navigation in active page '+name
def nested(label,ready,name):
 ui.tap(label,True);ui.wait(ready);q.shot('delivery-'+name)
def scroll_at(xshare,y1=.72,y2=.23):
 # Coordinates come from the observed current scene size, never an assumed device.
 root=q.tree();bounds=[n.get('bounds') for n in root.iter('node') if n.get('content-desc') in {'SELECT GAME MAP','FIELD GUIDE','ABOUT & LICENCES','REWARDS','SELECT MISSION'}]
 if not bounds:raise RuntimeError('No observed scroll scene')
 l,t,r,b=map(int,re.findall(r'\d+',bounds[-1]));x=int(l+(r-l)*xshare)
 active=[n for n in root.iter('node') if n.get('bounds')==bounds[-1] and n.get('content-desc') in {'SELECT GAME MAP','FIELD GUIDE','ABOUT & LICENCES','REWARDS','SELECT MISSION'}][-1]
 candidates=[]
 for n in active.iter('node'):
  if n.get('scrollable')!='true' or n.get('class') not in {'android.widget.ScrollView','android.view.View','android.webkit.WebView'}:continue
  a,c,d,e=map(int,re.findall(r'\d+',n.get('bounds')))
  if a<x<d and e-c>40:candidates.append((e-c,a,c,d,e))
 if not candidates:raise RuntimeError('No observed inner scroll at desired column')
 _,l,t,r,b=min(candidates)
 q.adb('shell','input','swipe',str(x),str(int(t+(b-t)*.82)),str(x),str(int(t+(b-t)*.18)),'350')
def main():
 mode=sys.argv[1]
 if mode=='phone_last':
  page('Towers','PLAY SURVIVAL','phone-towers')
  nested('Open saved games on this phone','Saved on this phone','phone-saves')
  ui.back();ui.wait('PLAY SURVIVAL');nested('Rewards','Defences','phone-rewards')
  for cat in ['Defences','Artillery','Support','Fortresses']:
   ui.tap('Rewards category '+cat);q.shot('delivery-phone-rewards-'+cat.lower())
  page('FFA','START FFA','phone-ffa');nested('Select Game Map and bots','Search maps','phone-maps');scroll_at(.80);scroll_at(.80);q.shot('delivery-phone-maps-scrolled')
  page('Guide','Research families','phone-guide');scroll_at(.80);q.shot('delivery-phone-guide-scroll')
  record('Focused regressions','Current APK Towers, retained save labels, all Rewards categories, Maps and Guide inner scroll captures')
  mode='phone_tail'
 if mode=='phone':
  page('Towers','PLAY SURVIVAL','phone-towers')
  ui.tap('Hard maps',True);ui.wait('Hard maps, 31, selected');ui.tap('Easy maps',True);ui.wait('Easy maps, 33, selected')
  ui.tap('Next Towers map',True);ui.wait('2 / 33');q.shot('delivery-phone-towers-next');ui.tap('Previous Towers map',True);ui.wait('1 / 33')
  nested('Open saved games on this phone','Saved on this phone','phone-saves')
  assert any('Load ' in n.get('content-desc','') for n in q.tree().iter('node')),'Retained saves missing'
  record('Towers selection and retained saves','Hard/Easy and next/previous update; existing LOAD/DELETE rows remain')
  ui.back();ui.wait('PLAY SURVIVAL');nested('Rewards','Defences','phone-rewards')
  for cat in ['Defences','Artillery','Support','Fortresses']:
   ui.tap('Rewards category '+cat);ui.wait('Rewards category '+cat);q.shot('delivery-phone-rewards-'+cat.lower())
  record('Rewards categories','All four categories open without crash; no purchase made')
  ui.back();ui.wait('PLAY SURVIVAL');nested('Play Survival','60 waves','phone-survival')
  nested('SAVED GAMES','Saved on this phone','phone-survival-saves')
 if mode in {'phone','phone_resume'}:
  page('Campaign','NEW CAMPAIGN','phone-campaign')
  page('Quick Game','levels completed','phone-quick')
  page('FFA','START FFA','phone-ffa');nested('Open single-player Challenge','PLAY CHALLENGE','phone-challenge')
  page('FFA','START FFA','phone-ffa-return');nested('Select Game Map and bots','Search maps','phone-maps')
  ui.tap('Search maps by name or author');q.adb('shell','input','text','maze');ui.wait('a_maze');q.shot('delivery-phone-maps-keyboard');ui.back();ui.wait('Search maps by name or author')
  ui.tap('Search maps by name or author');q.adb('shell','input','keyevent','123')
  for _ in range(4):q.adb('shell','input','keyevent','67')
  ui.back();ui.wait('Search maps by name or author');scroll_at(.80);q.shot('delivery-phone-maps-scrolled')
  record('Maps and keyboard','Search filters using real keyboard; Android Back dismisses keyboard; detail swipe captured for visual review')
  page('Guide','Research families','phone-guide');scroll_at(.80);q.shot('delivery-phone-guide-scroll')
  page('Hub','MATCHES','phone-hub');ui.tap('Rankings');ui.wait('Global');q.shot('delivery-phone-hub-rankings')
  page('About','Bundled licences','phone-about');nested('Bundled licences','Project information','phone-licences');ui.back();ui.wait('Bundled licences')
 if mode in {'phone','phone_resume','phone_tail'}:
  q.back_home();ui.tap('Settings');ui.wait('Music on');q.shot('delivery-phone-settings');ui.tap('PLAY GAMES');ui.wait('Play Games is off');q.shot('delivery-phone-play-games')
  q.back_home();ui.tap('Check for updates');ui.wait('Check again',seconds=20);q.shot('delivery-phone-updates');ui.tap('Close');q.back_home()
  page('Multiplayer','Player name','phone-multiplayer');ui.tap('Hide empty');q.shot('delivery-phone-multiplayer-filter');ui.tap('Hide empty');ui.back();q.back_home()
  page('Maze Escort','THE RECOVERED KEY','phone-maze');nested('SELECT MISSION','START MISSION','phone-missions');scroll_at(.23);q.shot('delivery-phone-missions-scroll');ui.back();ui.wait('THE RECOVERED KEY')
  record('Phone menu journey','All main menus and nested pages captured; Android Back returns, no public joins or account actions')
 elif mode=='small':
  q.profile('720x1280',320,1280,720);q.shot('delivery-small-home')
  for label,ready,name in [('Towers','PLAY SURVIVAL','towers'),('Quick Game','levels completed','quick'),('Maze Escort','THE RECOVERED KEY','maze'),('FFA','START FFA','ffa')]:page(label,ready,'small-'+name)
  nested('Select Game Map and bots','Search maps','small-maps')
  for _ in range(5):scroll_at(.80)
  q.shot('delivery-small-maps-scroll')
  page('Guide','Research families','small-guide');page('Hub','MATCHES','small-hub');page('Multiplayer','Player name','small-multiplayer')
  q.back_home();ui.tap('Settings');ui.wait('Music on');ui.tap('PLAY GAMES');ui.wait('Play Games is off');q.shot('delivery-small-play-games')
  record('Compact profile','Actual1280x720 density320; fixed-size controls, pager, readers and live room list captured')
 elif mode=='compact_spot':
  q.profile('720x1280',320,1280,720)
  page('FFA','START FFA','small-ffa');nested('Select Game Map and bots','Search maps','small-maps')
  for _ in range(5):scroll_at(.80)
  q.shot('delivery-small-maps-scroll')
  q.back_home();ui.tap('Settings');ui.wait('Music on');ui.tap('PLAY GAMES');ui.wait('Play Games is off');q.shot('delivery-small-play-games')
  record('Compact corrections','Final FFA group labels, Maps filter/credit and Play Games captured at1280x720 density320')
 elif mode=='tablet':
  q.profile('1536x2048',240,2048,1536);q.shot('delivery-tablet-home')
  for label,ready,name in [('Towers','PLAY SURVIVAL','towers'),('Campaign','NEW CAMPAIGN','campaign'),('Quick Game','levels completed','quick'),('Maze Escort','THE RECOVERED KEY','maze'),('FFA','START FFA','ffa')]:page(label,ready,'tablet-'+name)
  nested('Select Game Map and bots','Search maps','tablet-maps');page('FFA','START FFA','tablet-ffa-return');nested('Open single-player Challenge','PLAY CHALLENGE','tablet-challenge')
  page('Towers','PLAY SURVIVAL','tablet-towers-return');nested('Open saved games on this phone','Saved on this phone','tablet-saves');ui.back();ui.wait('PLAY SURVIVAL');nested('Play Survival','60 waves','tablet-survival');ui.back();ui.wait('PLAY SURVIVAL');nested('Rewards','Defences','tablet-rewards');ui.tap('Rewards category Defences');q.shot('delivery-tablet-defences')
  page('Guide','Research families','tablet-guide');page('Hub','MATCHES','tablet-hub');page('About','Bundled licences','tablet-about');page('Multiplayer','Player name','tablet-multiplayer')
  record('Tablet profile','Actual2048x1536 density240; bounded content and normal-sized actions across all main page families')
 elif mode=='game':
  q.profile('1080x2400',440,2400,1080)
  page('Multiplayer','Player name','phone-multiplayer');ui.tap('Player name, up to twelve characters, fixed mobile suffix');q.shot('delivery-multiplayer-keyboard');ui.back();ui.wait('JOIN LIVE GAME');q.shot('delivery-multiplayer-keyboard-return')
  page('Hub','MATCHES','phone-hub');ui.tap('Rankings');ui.wait('Global');q.shot('delivery-phone-hub-rankings')
  q.back_home();ui.tap('Check for updates');ui.wait('Check again',seconds=20);q.shot('delivery-phone-updates');ui.tap('Close');q.back_home()
  page('FFA','START FFA','phone-ffa-return');nested('Select Game Map and bots','Search maps','phone-maps')
  for _ in range(5):scroll_at(.80)
  q.shot('delivery-phone-maps-scrolled')
  credit=[n for n in q.tree().iter('node') if n.get('content-desc','').startswith('By ')]
  assert credit,'Map author/licence missing at end of scroll'
  l,t,r,b=map(int,re.findall(r'\d+',credit[-1].get('bounds')));assert b-t>=30,'Credit still clipped'
  record('Hub and Maps review','Compact Hub rows/ranking controls captured; full map author/licence reached via inner scroll')
  page('Maze Escort','THE RECOVERED KEY','game-maze');ui.tap('CONTINUE');ui.wait('Begin Escort',seconds=70);q.shot('delivery-maze-briefing');ui.tap('Begin Escort');ui.wait('Convoy 1×',seconds=20);ui.tap('Convoy 1×');ui.wait('Convoy 2×');q.shot('delivery-maze-live');ui.back();ui.wait('Return');ui.tap('Return');ui.wait('THE RECOVERED KEY');ui.back();q.back_home();q.shot('delivery-game-return-home')
  record('Real Maze return','Continue -> first briefing -> Begin Escort -> native live Convoy2x -> Return -> Home')
  package=q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1]
  actual=q.adb('shell','sha256sum',package).decode().split()[0];expected=hashlib.file_digest((q.ROOT/'app/build/outputs/apk/release/app-release.apk').open('rb'),'sha256').hexdigest();assert actual==expected
  (q.OUT/'installed-sha256.json').write_text(json.dumps({'installedSHA256':actual,'buildSHA256':expected,'matches':True},indent=2));record('Exact APK','Installed SHA256 matches delivery build')
 else:raise RuntimeError(mode)
try:main()
except Exception:
 traceback.print_exc()
 try:q.shot('delivery-failure-'+sys.argv[1])
 except Exception:pass
 raise
finally:
 if sys.argv[1]=='game':
  for args in [('shell','am','force-stop','com.rbabbit.warzonetowers.lab'),('shell','wm','size','1080x2400'),('shell','wm','density','320'),('shell','settings','put','system','font_scale','1.0'),('shell','wm','user-rotation','free','0'),('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity')]:
   try:q.raw_adb(*args,timeout=20)
   except Exception as e:print('Restore error',repr(e),flush=True)
 elapsed=time.monotonic()-q.START;q.budget['stages'].append({'name':'delivery journey '+sys.argv[1],'seconds':elapsed});q.budget['usedSeconds']=q.used+elapsed;q.budgetPath.write_text(json.dumps(q.budget,indent=2));(q.OUT/('checks-'+sys.argv[1]+'.json')).write_text(json.dumps(results,indent=2));print('Testing seconds',q.used+elapsed,flush=True)
