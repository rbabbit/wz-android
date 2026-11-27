import sys,time,json
from pathlib import Path
sys.path.insert(0,'work/quick-services-109');import live109 as l
sys.path.insert(0,'qa/war-table-09985');import ui
q=Path('work/quick-speed-110');ui.OUT=q
def e(s):return l.evaluate(s)
def sample():return e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({wall:Date.now(),game:g.QuickTowers.report().snapshot.gameTime,prep:g.QuickTowers.report().snapshot.prepSeconds});})()")
def menu():
 e("document.querySelector('[data-cw=wheel]').click();true")
 e("document.querySelector('[data-cw=menu]').click();true")
def toggle():
 menu();e("document.querySelector('#cw-sectors [data-cw=speed]').click();true");time.sleep(2)
results=[]
for speed in [2,1,2]:
 if speed==1 or results:toggle()
 a=sample();time.sleep(12);b=sample();results.append(dict(speed=speed,a=a,b=b,rate=(b['game']-a['game'])/(b['wall']-a['wall'])))
 print(results[-1],flush=True)
(q/'rates.json').write_text(json.dumps(results,indent=2))
menu();ui.shot('delivery-menu-2x')
