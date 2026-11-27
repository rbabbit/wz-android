from pathlib import Path
import sys,time,json,re,datetime
R=Path.cwd();Q=R/'work/campaign-wheel-111'
sys.path.insert(0,str(R/'work/quick-services-109'));import live109
sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.OUT=Q
DEADLINE=datetime.datetime.fromisoformat('2026-11-27T16:51:42+00:00').timestamp()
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
