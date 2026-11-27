from pathlib import Path
import sys,time,json,re,datetime
R=Path.cwd();Q=R/'work/rewards-feedback-119'
sys.path.insert(0,str(R/'work/quick-services-109'));import live109
sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.OUT=Q
DEADLINE=datetime.datetime.fromisoformat('2026-11-27T22:46:27.569232+00:00').timestamp()
def budget():
 if time.time()>=DEADLINE:raise RuntimeError('One-hour ceiling reached. Stop; extension requires explicit approval.')
def e(code):budget();return live109.evaluate(code)
def state():return e((Q/'state.js').read_text())
def wait(test,seconds=15):
 end=min(time.time()+seconds,DEADLINE);last=None
 while time.time()<end:
  try:
   last=state()
   if last and test(last):return last
  except Exception as ex:last=str(ex)
  time.sleep(.2)
 raise RuntimeError('State timeout: '+json.dumps(last)[:1600])
def tap(selector,edge=False):
 box=e("(()=>{let b=document.querySelector("+json.dumps(selector)+");if(!b||b.disabled)return null;let el=b.querySelector('.cw-sector-label')||b,r=el.getBoundingClientRect();if(!r.width||!r.height)return null;let x=r.x+r.width/2,y=r.y+r.height/2;return JSON.stringify({x,y,w:window.innerWidth,h:window.innerHeight,key:document.elementFromPoint(x,y)?.closest('[data-cw]')?.dataset.cw});})()")
 if not box:raise RuntimeError('No enabled visible target '+selector)
 dims=ui.adb('shell','wm','size').decode();w,h=map(int,re.findall(r'(\d+)x(\d+)',dims)[-1]);ui.adb('shell','input','tap',str(round(box['x']*w/box['w'])),str(round(box['y']*h/box['h'])))
 return box

def mainwheel():
 s=state()
 if s['wheel']['menu']:tap('#cw-centre');return wait(lambda s:s['wheel']['open'] and not s['wheel']['menu'])
 if not s['wheel']['open']:tap('#cw-shortcuts [data-cw=wheel]')
 return wait(lambda s:s['wheel']['open'] and not s['wheel']['menu'])
def menu():
 if not state()['wheel']['menu']:
  mainwheel();tap('#cw-sectors [data-cw=menu]')
 return wait(lambda s:s['wheel']['menu'])
def check(name,condition,detail=None):
 (Q/'checks.jsonl').open('a').write(json.dumps({'name':name,'passed':bool(condition),'detail':detail,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
 assert condition,name+': '+str(detail)
 print('PASS',name,flush=True)
def shot(name):budget();ui.shot(name)
if __name__=='__main__':print(json.dumps(state(),indent=2))

def headers():
 return e("""(()=>{let g=document.getElementById('warzone-game-frame')?.contentWindow;return JSON.stringify([document,g?.document].filter(Boolean).flatMap(doc=>{let w=doc.defaultView;return [...doc.querySelectorAll('.cw-panelbar')].filter(b=>b.getClientRects().length&&w.getComputedStyle(b).visibility!=='hidden').map(b=>{let c=b.querySelector('.cw-panelclose'),i=c?.querySelector('img'),s=c&&w.getComputedStyle(c),r=c?.getBoundingClientRect(),ir=i?.getBoundingClientRect();return {panel:b.parentElement.id,title:b.querySelector('strong')?.textContent,parentCount:doc.querySelectorAll('.cw-parent').length,buttons:b.querySelectorAll('button').length,icon:i?.getAttribute('src'),width:r?.width,height:r?.height,iconWidth:ir?.width,iconHeight:ir?.height,border:s?.borderWidth,background:s?.backgroundColor,shadow:s?.boxShadow,aria:c?.getAttribute('aria-label'),withinViewport:!!r&&r.left>=0&&r.right<=w.innerWidth&&r.top>=0&&r.bottom<=w.innerHeight};});}));})()""")

def inspect(name):
 h=headers();check(name+' header visible',len(h)==1,h)
 b=h[0]
 check(name+' discreet borderless chevron',b['buttons']==1 and b['parentCount']==0 and b['icon'].endswith('/caret-down.svg') and b['iconWidth']==14 and b['iconHeight']==14 and b['width']>=40 and b['height']>=40 and b['border']=='0px' and b['background']=='rgba(0, 0, 0, 0)' and b['shadow']=='none' and b['withinViewport'],b)
 (Q/('headers-'+name+'.json')).write_text(json.dumps(h,indent=2));shot(name)
 return b

def closed():
 wait(lambda s:not s['research'] and not s['help'] and not s['panels']['page'] and not s['panels']['buildOpen'])

def tap_panel(selector):
 # WebView accessibility can expose zero native bounds after wm size changes.
 # Use current document/frame geometry and still issue a real physical tap.
 box=e("""(()=>{let g=document.getElementById('warzone-game-frame')?.contentWindow;for(let doc of [document,g?.document].filter(Boolean)){let b=doc.querySelector("""+json.dumps(selector)+""");if(!b||b.disabled)continue;let r=b.getBoundingClientRect();if(!r.width||!r.height)continue;let x=r.x+r.width/2,y=r.y+r.height/2,w=doc.defaultView;if(w!==window){let fr=w.frameElement.getBoundingClientRect();x=fr.x+x*fr.width/w.innerWidth;y=fr.y+y*fr.height/w.innerHeight;}return JSON.stringify({x,y,w:window.innerWidth,h:window.innerHeight});}return null;})()""")
 assert box,'Missing visible control '+selector
 dims=ui.adb('shell','wm','size').decode();w,h=map(int,re.findall(r'(\d+)x(\d+)',dims)[-1])
 ui.adb('shell','input','tap',str(round(box['x']*w/box['w'])),str(round(box['y']*h/box['h'])))
 return box


def discreet(selector,name):
 b=e("""(()=>{let c=document.querySelector("""+json.dumps(selector)+"""),i=c?.querySelector('img'),s=c&&window.getComputedStyle(c),r=c?.getBoundingClientRect(),ir=i?.getBoundingClientRect();return JSON.stringify({icon:i?.getAttribute('src'),width:r?.width,height:r?.height,iconWidth:ir?.width,iconHeight:ir?.height,border:s?.borderWidth,background:s?.backgroundColor,shadow:s?.boxShadow,visible:!!c?.getClientRects().length,withinViewport:!!r&&r.left>=0&&r.right<=window.innerWidth&&r.top>=0&&r.bottom<=window.innerHeight});})()""")
 check(name+' discreet chevron',b and b['visible'] and b['icon'].endswith('/caret-down.svg') and b['iconWidth']==14 and b['iconHeight']==14 and b['width']>=40 and b['height']>=40 and b['border']=='0px' and b['background']=='rgba(0, 0, 0, 0)' and b['shadow']=='none' and b['withinViewport'],b)
 (Q/(name+'.json')).write_text(json.dumps(b,indent=2));shot(name)

