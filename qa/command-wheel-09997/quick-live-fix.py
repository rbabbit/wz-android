import check97 as q,json
css=(q.R/'app/src/main/assets/warzone/ui/command-wheel.css').read_text()
q.evaluate("(()=>{const s=document.createElement('style');s.textContent="+json.dumps(css)+";document.head.appendChild(s);return true})()")
def tap(label):
 code="(()=>{const e=[...document.querySelectorAll('#cw-root button')].find(e=>e.getAttribute('aria-label')==="+json.dumps(label)+");const r=e.getBoundingClientRect();return JSON.stringify({x:(r.x+r.width/2)/window.innerWidth*2400,y:(r.y+r.height/2)/window.innerHeight*1080});})()"
 p=q.evaluate(code);q.adb('shell','input','tap',str(round(p['x'])),str(round(p['y'])))
tap('Open command wheel');q.ui.wait('Close command wheel');q.shot('quick-fixed-live');tap('Build');q.shot('quick-build-fixed-live');print(q.evaluate('JSON.stringify(window.WarzoneCommandWheel.report())'))
