import check97 as q,json,time
def cw(label):
 p=q.evaluate("(()=>{const e=[...document.querySelectorAll('#cw-root button')].find(e=>e.getAttribute('aria-label')==="+json.dumps(label)+");if(!e)return null;const r=e.getBoundingClientRect();return JSON.stringify({x:(r.x+r.width/2)/window.innerWidth,y:(r.y+r.height/2)/window.innerHeight});})()")
 import re
 size=q.adb('shell','wm','size').decode();w,h=map(int,re.findall(r'(\d+)x(\d+)',size)[-1]);q.adb('shell','input','tap',str(round(p['x']*w)),str(round(p['y']*h)))
q.ui.tap('Quick Game');q.ui.tap('PLAY LEVEL 1');q.ui.wait('Wave 1',45);q.shot('final-quick6');cw('Open command wheel');q.ui.wait('Close command wheel');q.shot('final-quick-wheel6');cw('Build');q.shot('final-quick-build6');cw('Menu');q.ui.wait('Close game menu');cw('Return to main menu');q.ui.wait('Return');q.shot('quick-return6');print(q.ui.labels()[-10:],flush=True)
