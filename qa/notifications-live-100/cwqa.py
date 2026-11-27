import check100 as q,json,re
def tap(label):
 p=q.evaluate("(()=>{const e=[...document.querySelectorAll('#cw-root button')].find(e=>e.getAttribute('aria-label')==="+json.dumps(label)+");if(!e)return null;const r=e.getBoundingClientRect();return JSON.stringify({x:(r.x+r.width/2)/window.innerWidth,y:(r.y+r.height/2)/window.innerHeight});})()")
 size=q.adb('shell','wm','size').decode();w,h=map(int,re.findall(r'(\d+)x(\d+)',size)[-1]);q.adb('shell','input','tap',str(round(p['x']*w)),str(round(p['y']*h)))
def layout(name):
 r=q.evaluate("(()=>{const ids=['cw-header','cw-wheel','cw-units','cw-menu','quick-towers-picker'];return JSON.stringify({ui:window.WarzoneCommandWheel.report(),viewport:[window.innerWidth,window.innerHeight],bounds:ids.map(id=>{const e=document.getElementById(id);return e&&{id,hidden:e.hidden,display:getComputedStyle(e).display,rect:e.getBoundingClientRect().toJSON()}})});})()")
 (q.O/(name+'.json')).write_text(json.dumps(r,indent=2));q.shot(name)
