import sys,time,json
from pathlib import Path
sys.path.insert(0,'work/quick-services-109');import live109 as l
q=Path('work/quick-speed-110')
def e(s):return l.evaluate(s)
def state():return e((q/'state.js').read_text())
end=time.monotonic()+100
while time.monotonic()<end:
 s=state()
 if s.get('s'):break
 time.sleep(2)
else:raise RuntimeError('No native snapshot')
print(json.dumps(s),flush=True)
e("document.querySelector('[data-cw=wheel]').click();true")
e("document.querySelector('[data-cw=menu]').click();true")
(q/'menu-before-speed.json').write_text(json.dumps(state(),indent=2))
e("document.querySelector('#cw-sectors [data-cw=speed]').click();true")
time.sleep(2)
print('TOGGLED',json.dumps(state()),flush=True)
(q/'after-speed.json').write_text(json.dumps(state(),indent=2))
