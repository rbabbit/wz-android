from qa114 import *
import hashlib,subprocess

def native():
 return e("""(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,c=g.__warzoneCommands.report(),t=g.__kalaWarzoneTouch.report();return JSON.stringify({units:c.snapshot?.selectedUnits,lock:t.combatLockState,requested:t.combatLockRequested,pending:c.headerRequest,opening:c.sidebarOpening,last:window.WarzoneCommandWheel.report().lastResult,notice:document.getElementById('cw-notice')?.hidden});})()""")

def nw(test,seconds=12):
 end=min(time.time()+seconds,DEADLINE);last=None
 while time.time()<end:
  last=native()
  if test(last):return last
  time.sleep(.15)
 raise RuntimeError('Native state timeout '+json.dumps(last)[:2000])

def selected(n):return {u['id']:(u['x'],u['y']) for u in n['units'] if not u.get('constructor')}

def hold(direction,name):
 pad=next((b for a,d,b in ui.labels() if d.startswith('Army steering.')),None)
 assert pad,'Actual native steering pad absent'
 l,t,r,b=map(int,re.findall(r'\d+',pad));dx,dy=direction
 x=round((l+r)/2+dx*(r-l)*.32);y=round((t+b)/2+dy*(b-t)*.32)
 before=native();ids=set(selected(before));assert ids
 p=subprocess.Popen([ui.ADB,'-s','emulator-5562','shell','input','swipe',str(x),str(y),str(x),str(y),'3600'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 samples=[];end=time.time()+4
 while p.poll() is None and time.time()<end:
  samples.append(native());time.sleep(.15)
 p.communicate(timeout=8)
 during=any(any(u.get('order')==2 for u in n['units'] if u['id'] in ids) for n in samples)
 after=nw(lambda n:all(u.get('order')!=2 for u in n['units'] if u['id'] in ids))
 moved=selected(after)!=selected(before)
 check(name+' native MOVE while physically held',during,samples)
 check(name+' actual unit positions changed',moved,{'before':before,'after':after})
 check(name+' release clears MOVE',True,after)
 (Q/(name+'-native.json')).write_text(json.dumps({'before':before,'samples':samples,'after':after},indent=2))
 shot(name)
 return after

def bo():
 mainwheel();tap('#cw-sectors [data-cw=build]');wait(lambda s:s['panels']['buildOpen'] and not s['wheel']['busy']);return nw(lambda n:n['pending'] is None and not n['opening'])
def bc():
 tap_panel('#wt-build-sidebar .cw-panelclose');wait(lambda s:not s['panels']['buildOpen']);nw(lambda n:n['lock'] and not n['lock']['suspended'] and bool(n['units']))

with (Q/'final114.apk').open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
package=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[1]
check('Exact installed APK',digest==ui.adb('shell','sha256sum',package).decode().split()[0],digest)
(Q/'installed-identity.json').write_text(json.dumps({'sha256':digest,'packagePath':package},indent=2))
ui.tap('Campaign');ui.tap('CONTINUE');ui.tap('Load Alpha campaign, Campaign checkpoint')
wait(lambda s:s.get('campaign') and s['campaign'].get('worldSafe') and bool(s.get('wheel')),90)
if not native()['requested']:mainwheel();tap('#cw-sectors [data-cw=combat]')
nw(lambda n:n['lock'] and n['lock']['enabled'] and not n['lock']['suspended'] and len(n['lock']['selectedIds'])==4)
hold((1,0),'wide-right')
hold((-1,0),'wide-left')
n=bo();check('Build opens after steering',n['last']['accepted'] and n['notice'])
tap_panel('#wt-build-sidebar [data-category=STRUCTURES]')
art=e("""(()=>{let i=document.querySelector('#wt-sidebar-catalogue [data-build=A0CommandCentre] img');return JSON.stringify({src:i?.getAttribute('src'),loaded:i?.complete&&i.naturalWidth>0,size:[i?.naturalWidth,i?.naturalHeight]});})()""")
import zipfile
with zipfile.ZipFile(Q/'final114.apk') as z:art['sha256']=hashlib.sha256(z.read('assets/warzone/build-icons/A0CommandCentre.png')).hexdigest()
check('Correct official HQ artwork loaded',art['loaded'] and art['sha256']=='7f5fc56bf8a713828825a3c60d33b19b3f7764341197c7ffeb587efe7419f4ba',art)
shot('wide-correct-HQ');bc()
n=bo();check('Direct Build-close-Build regression',n['last']['accepted'] and n['notice'] and n['pending'] is None);bc()
hold((0,-1),'wide-up-after-Build-return')
ui.adb('shell','wm','size','1280x720');wait(lambda s:s['campaign'] and s['campaign']['worldSafe'])
hold((0,1),'compact-down')
bo();shot('compact-correct-HQ');bc()
hold((1,0),'compact-right-after-return')
ui.adb('shell','wm','size','2400x1080')
check('Focused checks finished before original ceiling',time.time()<DEADLINE)
(Q/'test-completed.json').write_text(json.dumps({'completedUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stoppedWhenRelevantChecksComplete':True},indent=2))
print('Focused native movement, release, Build return, art and compact checks complete.',flush=True)
