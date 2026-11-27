import check100 as q,json,re,time
def wait(code,seconds=12):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  try:r=q.evaluate(code)
  except RuntimeError as e:
   if "observer result unavailable" not in str(e):raise
   continue
  if r:return r
  time.sleep(.2)
 raise RuntimeError('Observable state not reached: '+code[:120])
def tap(selector):
 r=q.evaluate("(()=>{const frame=document.getElementById('warzone-game-frame'),g=frame?.contentWindow;const e=document.querySelector("+json.dumps(selector)+")||g?.document.querySelector("+json.dumps(selector)+");if(!e)return null;const r=e.getBoundingClientRect(),f=e.ownerDocument===document?{x:0,y:0}:frame.getBoundingClientRect();return JSON.stringify({x:(r.x+f.x+r.width/2)/window.innerWidth,y:(r.y+f.y+r.height/2)/window.innerHeight,disabled:e.disabled});})()")
 assert r and not r['disabled'],(selector,r)
 size=q.adb('shell','wm','size').decode();w,h=map(int,re.findall(r'(\d+)x(\d+)',size)[-1]);q.adb('shell','input','tap',str(round(r['x']*w)),str(round(r['y']*h)))
def frameReport():
 return q.evaluate("(()=>{const e=document.getElementById('wt-intelligence-panel'),g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({rect:e.getBoundingClientRect().toJSON(),intel:g.__warzoneIntelligence.report(),ui:window.WarzoneCommandWheel.report()});})()")
