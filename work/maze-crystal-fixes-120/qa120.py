from pathlib import Path
import sys,time,json
R=Path.cwd();Q=R/'work/maze-crystal-fixes-120';sys.path.insert(0,str(Q));import routes120 as routes
sys.path.insert(0,str(R/'work/quick-services-109'));import live109
ui=routes.ui;ui.OUT=Q

def e(code):return live109.evaluate(code)
def state():return e((Q/'state.js').read_text())
def wait(test,seconds=15):
 end=time.time()+seconds;last=None
 while time.time()<end:
  try:last=state()
  except RuntimeError as ex:
   last={"observerStartupWait":str(ex)};continue
  if last and test(last):return last
  time.sleep(.15)
 raise RuntimeError('State timeout: '+json.dumps(last)[:1800])
def native_tap(label):
 s=routes.native();b=next(b for b in reversed(s['controls']) if b['text']==label and b['enabled']);l,t,r,d=b['bounds'];ui.adb('shell','input','tap',str((l+r)//2),str((t+d)//2))
def tap(selector):
 b=e('''(()=>{const b=[...document.querySelectorAll('''+json.dumps(selector)+''')].find(b=>{const r=(b.querySelector('.cw-sector-label')||b).getBoundingClientRect();return r.width&&r.height&&document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest('button')===b;});if(!b||b.disabled)return null;const r=(b.querySelector('.cw-sector-label')||b).getBoundingClientRect();return JSON.stringify({x:r.x+r.width/2,y:r.y+r.height/2,w:window.innerWidth,h:window.innerHeight});})()''');assert b,selector
 import re
 w,h=map(int,re.findall(r'(\d+)x(\d+)',ui.adb('shell','wm','size').decode())[-1]);ui.adb('shell','input','tap',str(round(b['x']*w/b['w'])),str(round(b['y']*h/b['h'])))
def check(name,passed,detail=None):
 row=dict(name=name,passed=bool(passed),detail=detail)
 with (Q/'checks.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 assert passed,name+': '+str(detail)
 print('PASS',name,flush=True)
if __name__=='__main__':print(json.dumps(state(),indent=2))
