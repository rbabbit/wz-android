from qa113 import *
import hashlib

def native():
 return e("""(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,c=g.__warzoneCommands.report(),t=g.__kalaWarzoneTouch.report();return JSON.stringify({build:c.buildOpen,pending:c.headerRequest,opening:c.sidebarOpening,selecting:c.selectingTrucks,group:c.nativeBuildGroup,selected:c.snapshot?.selectedUnits,exiting:c.exitingBuild,native:c.nativeMenu,closing:c.nativeClosing,placement:c.placement,tool:c.nativeToolReady,combatRequested:t.combatLockRequested,combat:t.combatLockState,notice:{text:document.getElementById('cw-notice')?.innerText,hidden:document.getElementById('cw-notice')?.hidden},last:window.WarzoneCommandWheel.report().lastResult});})()""")

def wait_native(test,seconds=15):
 end=time.time()+seconds;last=None
 while time.time()<end:
  last=native()
  if test(last):return last
  time.sleep(.2)
 raise RuntimeError('Native state timeout '+json.dumps(last)[:1800])

def build_open():
 mainwheel();tap('#cw-sectors [data-cw=build]')
 wait(lambda s:s['panels']['buildOpen'] and not s['wheel']['busy'])
 return wait_native(lambda n:n['pending'] is None and not n['opening'] and not n['selecting'])

def build_close():
 tap_panel('#wt-build-sidebar .cw-panelclose')
 wait(lambda s:not s['panels']['buildOpen'])
 return wait_native(lambda n:not n['exiting'] and not n['closing'] and n['pending'] is None)

def art_and_selection(name):
 tap_panel('#wt-build-sidebar [data-category=STRUCTURES]')
 art=e("""(()=>{let b=document.querySelector('#wt-sidebar-catalogue [data-build=A0CommandCentre]'),i=b?.querySelector('img');return JSON.stringify({src:i?.getAttribute('src'),loaded:i?.complete&&i.naturalWidth>0,footprint:!!b?.querySelector('.wt-native-art-label'),size:i?[i.naturalWidth,i.naturalHeight]:null});})()""")
 end=time.time()+8
 while not art.get('loaded') and time.time()<end:
  time.sleep(.2);art=e("(()=>{let i=document.querySelector('#wt-sidebar-catalogue [data-build=A0CommandCentre] img');return JSON.stringify({src:i?.getAttribute('src'),loaded:i?.complete&&i.naturalWidth>0,footprint:false,size:i?[i.naturalWidth,i.naturalHeight]:null});})()")
 check(name+' native HQ thumbnail',art.get('loaded') and art.get('src')=='/warzone/build-icons/A0CommandCentre.png' and not art.get('footprint'),art)
 shot(name+'-hq-art')
 tap_panel('#wt-sidebar-catalogue [data-build=A0PowerGenerator]')
 n=wait_native(lambda n:n['placement']=='A0PowerGenerator' and n['tool'])
 paint=e("""(()=>{let b=document.querySelector('#wt-sidebar-catalogue [data-build=A0PowerGenerator]');return JSON.stringify({active:b.classList.contains('active'),pressed:b.getAttribute('aria-pressed'),bg:window.getComputedStyle(b).backgroundColor,text:window.getComputedStyle(b.querySelector('strong')).color,cost:window.getComputedStyle(b.querySelector(':scope > small')).color});})()""")
 check(name+' selected generator readable',paint['active'] and paint['pressed']=='true' and paint['bg']=='rgb(71, 48, 14)' and paint['text']=='rgb(246, 244, 237)' and paint['cost']=='rgb(246, 244, 237)',paint)
 check(name+' native constructors retained',len(n['group'])==3 and {x['id'] for x in n['selected'] if x.get('constructor')}==set(n['group']),n['group'])
 (Q/(name+'-build-state.json')).write_text(json.dumps({'art':art,'paint':paint,'native':n},indent=2));shot(name+'-selected-generator')

with (Q/'final113.apk').open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
package=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[1]
check('Exact installed APK',digest==ui.adb('shell','sha256sum',package).decode().split()[0],digest)
(Q/'installed-identity.json').write_text(json.dumps({'sha256':digest,'packagePath':package},indent=2))
ui.tap('Campaign');ui.tap('CONTINUE');ui.tap('Load Alpha campaign, Campaign checkpoint')
wait(lambda s:s.get('campaign') and s['campaign'].get('worldSafe') and bool(s.get('wheel')),90)
if not native()['combatRequested']:
 mainwheel();tap('#cw-sectors [data-cw=combat]')
wait_native(lambda n:n['combatRequested'] and n['combat']['enabled'])
check('All Combat ON before regression',True)
for i in range(3):
 n=build_open();check('Wide Build reopening '+str(i+1),n['last']['key']=='build' and n['last']['accepted'] and n['pending'] is None and n['notice']['hidden'],n['last'])
 if i==0:art_and_selection('wide')
 build_close()
wait_native(lambda n:n['combat']['enabled'] and set(n['combat']['selectedIds'])==set(n['combat']['commandableIds']))
check('All Combat native selection restored after Build',True,native()['combat'])

# Preserve original toggle semantics: the existing control still closes a
# visible Build catalogue, then can open it again after its request completes.
build_open();tap_panel('#wt-build-sidebar .cw-panelclose');wait(lambda s:not s['panels']['buildOpen'])
mainwheel();tap('#cw-sectors [data-cw=research]');wait(lambda s:s['research'] and not s['wheel']['busy']);check('Research after Build succeeds',state()['wheel']['lastResult']['accepted']);tap_panel('#blocknight-research-shell .cw-panelclose');wait(lambda s:not s['research'])
mainwheel();tap('#cw-sectors [data-cw=factory]');wait(lambda s:s['panels']['page']=='factory' and not s['wheel']['busy']);check('Manufacturing after Build succeeds',state()['wheel']['lastResult']['accepted']);tap_panel('#wt-command-pages .cw-panelclose');wait(lambda s:not s['panels']['page'])

ui.adb('shell','wm','size','1280x720')
n=build_open();check('Compact Build opening',n['last']['accepted'] and n['pending'] is None);art_and_selection('compact');build_close()
n=build_open();check('Compact Build reopening',n['last']['accepted'] and n['pending'] is None and n['notice']['hidden']);build_close()
mainwheel();s=state();check('Main wheel input restored',s['wheel']['open'] and len(s['sectors'])==7)
ui.back();ui.adb('shell','wm','size','2400x1080')
print('Required focused regression checks complete.',flush=True)
