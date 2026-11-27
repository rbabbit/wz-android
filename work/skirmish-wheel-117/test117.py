from qa117 import *
import routes117 as routes
import hashlib

def route_tap(text):
 s=routes.native();b=next((b for b in reversed(s['controls']) if b['text']==text and b['enabled']),None)
 assert b,'No native button '+text+': '+str(s['controls'])
 l,t,r,bottom=b['bounds'];assert r>l and bottom>t
 ui.adb('shell','input','tap',str((l+r)//2),str((t+bottom)//2))
def core():
 return e("""(()=>{let g=document.getElementById('warzone-game-frame')?.contentWindow,c=g?.__warzoneCommands?.report(),t=g?.__kalaWarzoneTouch?.report();return JSON.stringify({pending:c?.headerRequest,opening:c?.sidebarOpening,exiting:c?.exitingBuild,closing:c?.nativeClosing,selecting:c?.selectingTrucks,group:c?.nativeBuildGroup,selected:c?.snapshot?.selectedUnits,frames:t?.nativeRenderFrames,music:[document,g?.document].filter(Boolean).some(d=>{let p=d.getElementById('wt-map-music-menu');return p&&!p.hidden;}),notice:document.getElementById('cw-notice')?.hidden,last:window.WarzoneCommandWheel?.report()?.lastResult});})()""")
def cwait(test,seconds=15):
 end=min(time.time()+seconds,DEADLINE);last=None
 while time.time()<end:
  last=core()
  if test(last):return last
  time.sleep(.15)
 raise RuntimeError('Native command state timeout '+json.dumps(last)[:1400])
def ready():return wait(lambda s:s.get('worldReady') and s.get('sectors') and s['wheel']['mode']=='skirmish',90)
def bo():
 mainwheel();tap('#cw-sectors [data-cw=build]');wait(lambda s:s['panels'] and s['panels']['buildOpen'] and not s['wheel']['busy']);return cwait(lambda n:n['pending'] is None and not n['opening'] and not n['selecting'])
def bc():
 tap_panel('#wt-build-sidebar .cw-panelclose');wait(lambda s:not s['panels']['buildOpen']);cwait(lambda n:not n['exiting'] and not n['closing'] and n['pending'] is None)
def geometry(s):return {k:round(s['wheelRect'][k],2) for k in ['x','y','width','height']}
def viewport(width,height):return wait(lambda s:abs(s['wheel']['viewport'][0]/s['wheel']['viewport'][1]-width/height)<.015)
def save_state():return e("document.getElementById('warzone-game-frame').contentWindow.WarzoneSavedGames.report()")
def saved(seconds=22):
 end=min(time.time()+seconds,DEADLINE);last=None
 while time.time()<end:
  last=save_state()
  if not last['busy'] and last['phase'] in ['saved','error']:return last
  time.sleep(.15)
 raise RuntimeError('Native save did not settle '+json.dumps(last))
def journey(name,compact=False):
 s=ready();check(name+' native frame and map ready',core()['frames']>2,{'ffa':s.get('ffa'),'compatibility':s.get('compatibility'),'compression':s.get('compression')})
 mainwheel();s=state();expected=['menu','build','factory','patrol','units','combat','research']
 check(name+' Campaign main wheel and clean header',[b['key'] for b in s['sectors']]==expected and not s['headerActions'],s)
 initial=geometry(s);shot(name+'-main-wheel')
 menu();s=state();keys=[b['key'] for b in s['sectors']]
 check(name+' same-position menu wheel',geometry(s)==initial and not s['sideMenu'] and keys[:5]==['save','queue','players','music','help'] and 'return' not in keys,s)
 check(name+' supported mode services retained',e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,docs=[document,g.document];return JSON.stringify(['rewards','satellite'].every(k=>{let id=k==='rewards'?'blocknight-rewards':'blocknight-lassat',b=docs.map(d=>d.getElementById(id)).find(Boolean);return !b||b.style.display==='none'||!!document.querySelector('#cw-sectors [data-cw='+k+']');}));})()"),keys)
 shot(name+'-menu-wheel');tap('#cw-centre');s=wait(lambda s:s['wheel']['open'] and not s['wheel']['menu']);check(name+' menu close restores normal wheel',geometry(s)==initial and [b['key'] for b in s['sectors']]==expected)
 menu();ui.back();s=wait(lambda s:s['wheel']['open'] and not s['wheel']['menu']);check(name+' Android Back restores normal wheel',geometry(s)==initial)
 n=bo();check(name+' Build opens',n['last']['accepted'] and n['notice'] and len(n['group'])>0,n);inspect(name+'-build');bc()
 n=bo();check(name+' direct Build-close-Build',n['last']['accepted'] and n['pending'] is None and n['notice'],n);bc()
 for key,selector,test in [('research','#blocknight-research-shell .cw-panelclose',lambda s:s['research']),('factory','#wt-command-pages .cw-panelclose',lambda s:s['panels']['page']=='factory')]:
  mainwheel();tap('#cw-sectors [data-cw='+key+']');wait(lambda s:test(s) and not s['wheel']['busy']);check(name+' '+key+' opens through native controls',core()['last']['accepted']);inspect(name+'-'+key);tap_panel(selector);closed()
 for key in ['queue','players']:
  menu();tap('#cw-sectors [data-cw='+key+']');wait(lambda s:s['panels']['page']==key and not s['wheel']['busy']);check(name+' '+key+' opens through menu',core()['last']['accepted']);inspect(name+'-'+key);tap_panel('#wt-command-pages .cw-panelclose');closed()
 menu();tap('#cw-sectors [data-cw=music]');cwait(lambda n:n['music']);check(name+' Music menu opens',True);ui.back();cwait(lambda n:not n['music'])
 menu();tap('#cw-sectors [data-cw=help]');wait(lambda s:s['help'] and not s['wheel']['busy']);inspect(name+'-help');tap_panel('#warzone-towers-help .cw-panelclose');wait(lambda s:not s['help'])
 menu();tap('#cw-sectors [data-cw=save]');saved_state=saved();check(name+' native Save finishes and resumes',saved_state['phase']=='saved' and not saved_state['error'],saved_state);shot(name+'-save-result')
 mainwheel();check(name+' input restored after menu services',state()['wheel']['open'])
 if compact:
  ui.adb('shell','wm','size','1280x720');s=viewport(1280,720);initial=geometry(s);shot(name+'-compact-main')
  menu();s=state();check(name+' compact menu shares footprint',geometry(s)==initial and not s['sideMenu'] and not s['headerActions'],s);shot(name+'-compact-menu');tap('#cw-centre');wait(lambda s:s['wheel']['open'] and not s['wheel']['menu']);ui.adb('shell','wm','size','2400x1080');viewport(2400,1080)
 tap('#cw-centre');wait(lambda s:not s['wheel']['open']);print(name+' relevant wheel journey passed',flush=True)

def leave_battle(expected):
 ui.back();ui.wait('Return to main menu?',12);ui.tap('Return');r=routes.wait(lambda s:s[expected] is not None,25);check(expected+' restored through Android Back return',True,{k:v for k,v in r.items() if k not in ['controls','installedMaps']});return r

if __name__=='__main__':
 with (Q/'final117.apk').open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
 path=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[1]
 check('Exact installed APK',digest==ui.adb('shell','sha256sum',path).decode().split()[0],digest);(Q/'installed-identity.json').write_text(json.dumps({'sha256':digest,'packagePath':path},indent=2))
 ui.tap('FFA');routes.wait(lambda s:s['ffaSetup'] is not None);route_tap('START FFA');journey('ffa',True)
