import qa,time,json

def state():return qa.h['route']('state')
def labels():return [c['text']for c in state()['controls']if c['enabled']]
def wait_label(label,seconds=20):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  s=state();b=next((b for b in reversed(s['controls'])if b['enabled']and(b['text']==label or b.get('description')==label)),None)
  if b:return b
  time.sleep(.2)
 raise RuntimeError('Native button unavailable '+label+': '+str(labels()))
def tap(label):
 b=wait_label(label);l,t,r,bottom=b['bounds'];qa.h['tap']((l+r)/2,(t+bottom)/2)
def home():
 s=qa.h['route']('home')
 for _ in range(4):
  end=time.monotonic()+20
  while not s['controls']:
   if time.monotonic()>end:raise RuntimeError('Native screen did not finish mounting')
   time.sleep(.15);s=state()
  controls=[c for c in s['controls']if c['enabled']]
  if any(c['text']=='Towers'for c in controls):return
  back=next((c for c in controls if c['text'] in ['‹ BACK','BACK','Back'] or c.get('description','').lower().startswith('back to')),None)
  if not back:raise RuntimeError('No Home return: '+str(controls))
  l,t,r,b=back['bounds'];qa.h['tap']((l+r)/2,(t+b)/2);s=state()
 raise RuntimeError('Nested Home route failed')
def launch(path):
 home()
 for label in path:tap(label)
 qa.wait('!!window.__warzoneCommands?.report()?.snapshot||!!window.QuickTowers?.report()?.snapshot',120)
