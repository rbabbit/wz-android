import sys,time,json,re,io,hashlib,traceback,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).parent));import ui91 as q
ui=q.ui;results=[];density=2.0
def scenes(t):
 return [n for n in t.iter('node') if n.get('class')=='android.view.ViewGroup' and n.get('content-desc') and any(c.get('content-desc')=='Back to previous page' for c in n.findall('node'))]
def wait_dest(name,seconds=10):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  t=q.tree();ss=scenes(t)
  if name=='HOME':
   if not ss and any('Home, Warzone' in n.get('content-desc','') for n in t.iter('node')):return t
  elif ss and ss[-1].get('content-desc')==name:return t
 raise RuntimeError('Footer destination not reached: '+name)
def capture(name,t=None):
 t=t if t is not None else q.tree();data=q.adb('exec-out','screencap','-p');im=Image.open(io.BytesIO(data));(q.OUT/(name+'.png')).write_bytes(data);(q.OUT/(name+'.xml')).write_bytes(ET.tostring(t));im=im.convert('RGB');im.thumbnail((1400,900));im.save(q.OUT/(name+'.jpg'));print(name,flush=True)
def check(name):
 t=q.tree();ss=scenes(t);assert ss,'Missing shared footer: '+name;s=ss[-1]
 back=[n for n in s.iter('node') if n.get('content-desc')=='Back to previous page'][-1]
 tag=[n for n in s.iter('node') if n.get('text')=='STRATEGY BY DESIGN'][-1]
 box=lambda n:list(map(int,re.findall(r'\d+',n.get('bounds'))))
 sl,st,sr,sb=box(s);bl,bt,br,bb=box(back);tl,tt,tr,tb=box(tag)
 assert bt>=sb-round(28*density)-2 and bb<=sb and br-bl<=round(100*density),'Back stretches outside existing rail'
 assert abs((tl+tr)-(sl+sr))<=3,'Tagline not centred on rail'
 assert br+round(8*density)<=tl,'Back/tagline overlap'
 assert tag.get('clickable')=='false' and back.get('enabled')=='true'
 capture(name,t);results.append({'screen':name,'scene':s.get('content-desc'),'backBounds':box(back),'taglineBounds':box(tag),'footerFits':True})
def back(expected=None):
 ui.tap('Back to previous page')
 if expected:return wait_dest(expected)
 return q.tree()
def home():
 for _ in range(5):
  t=q.tree()
  if not scenes(t):return wait_dest('HOME')
  back()
 raise RuntimeError('Footer did not return Home')
def page(label,ready,name):
 home();ui.tap(label);ui.wait(ready);check(name)
def nested(label,ready,name):ui.tap(label,True);ui.wait(ready);check(name)
def main():
 global density
 mode=sys.argv[1]
 if mode=='all':
  home();capture('home-unchanged')
  page('Campaign','NEW CAMPAIGN','campaign');nested('CONTINUE','Saved on this phone','campaign-saves');back('CAMPAIGN');back('HOME')
  page('Towers','PLAY SURVIVAL','towers');nested('Open saved games on this phone','Saved on this phone','towers-saves');back('TOWERS')
  nested('Rewards','Defences','rewards');ui.tap('Rewards category Defences');check('rewards-defences');back('TOWERS')
  nested('Play Survival','60 waves','survival');nested('SAVED GAMES','Saved on this phone','survival-saves');back('SURVIVAL');back('TOWERS');back('HOME')
  page('Quick Game','levels completed','quick-game');back('HOME')
  page('FFA','START FFA','ffa');nested('FFA SAVES','Saved on this phone','ffa-saves');back('FFA')
  nested('Select Game Map and bots','Search maps','maps');ui.tap('Search maps by name or author');q.adb('shell','input','keyevent','4');check('maps-keyboard-return');back('FFA')
  nested('Open single-player Challenge','PLAY CHALLENGE','challenge');nested('SAVES','Saved on this phone','challenge-saves');back('CHALLENGE');back('FFA');back('HOME')
  page('Maze Escort','THE RECOVERED KEY','maze');nested('SELECT MISSION','START MISSION','maze-missions');back('MAZE ESCORT');back('HOME')
  page('Guide','Research families','guide');ui.tap('Research foundations',True);check('guide-family');back();ui.wait('Research families');back('HOME')
  page('Hub','MATCHES','hub');ui.tap('Rankings');ui.wait('Global');check('hub-rankings');home()
  page('About','Bundled licences','about');nested('Bundled licences','Project information','about-catalogue');back();ui.wait('Bundled licences');nested('Third-party notices','following files are licensed','about-notice');back();ui.wait('Bundled licences');back('HOME')
 elif mode=='tail':
  page('About','Bundled licences','about');nested('Third-party notices','following files are licensed','about-notice');back();ui.wait('Bundled licences');back('HOME')
 if mode in {'all','tail'}:
  ui.tap('Settings');ui.wait('Music on');capture('settings-unchanged');ui.tap('PLAY GAMES');ui.wait('Play Games is off');check('play-games');back('HOME')
  ui.tap('Check for updates');ui.wait('Check again',seconds=20);capture('updates-unchanged');ui.tap('Close');home()
  page('Multiplayer','Player name','multiplayer');back('HOME');capture('all-pages-return-home')
 elif mode in {'compact','tablet'}:
  tablet=mode=='tablet';density=1.5 if tablet else 2.0
  q.profile('1536x2048' if tablet else '720x1280',240 if tablet else 320,2048 if tablet else 1280,1536 if tablet else 720)
  for label,ready,title in [('Campaign','NEW CAMPAIGN','CAMPAIGN'),('Towers','PLAY SURVIVAL','TOWERS'),('Guide','Research families','FIELD GUIDE'),('Multiplayer','Player name','MULTIPLAYER')]:
   page(label,ready,mode+'-'+label.lower())
   if not tablet and title=='CAMPAIGN':
    s=scenes(q.tree())[-1];b=[n for n in s.iter('node') if n.get('content-desc')=='Back to previous page'][-1];l,t,r,bt=map(int,re.findall(r'\d+',b.get('bounds')))
    q.adb('shell','input','tap',str((l+r)//2),str(t-round(8*density)));wait_dest('HOME');results.append({'expandedBackTarget':True})
   else:back('HOME')
 else:raise RuntimeError(mode)
 package=q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1];actual=q.adb('shell','sha256sum',package).decode().split()[0];expected=hashlib.file_digest((q.ROOT/'app/build/outputs/apk/release/app-release.apk').open('rb'),'sha256').hexdigest();assert actual==expected
 (q.OUT/'installed-sha256.json').write_text(json.dumps({'installedSHA256':actual,'buildSHA256':expected,'matches':True},indent=2))
try:main()
except Exception:
 traceback.print_exc()
 try:capture('failure-'+sys.argv[1])
 except Exception:pass
 raise
finally:
 if sys.argv[1]=='tablet':
  for args in [('shell','am','force-stop','com.rbabbit.warzonetowers.lab'),('shell','wm','size','1080x2400'),('shell','wm','density','320'),('shell','wm','user-rotation','free','0'),('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity')]:
   try:q.raw_adb(*args,timeout=15)
   except Exception as e:print('Restore error',repr(e),flush=True)
 elapsed=time.monotonic()-q.START;q.budget['stages'].append({'name':'Footer checks '+sys.argv[1],'seconds':elapsed});q.budget['usedSeconds']=q.used+elapsed;q.budgetPath.write_text(json.dumps(q.budget,indent=2));(q.OUT/('checks-'+sys.argv[1]+'.json')).write_text(json.dumps(results,indent=2));print('Total test seconds',q.used+elapsed,flush=True)
