from pathlib import Path
import http.server,threading,subprocess,zipfile,json
Q=Path(__file__).resolve().parent
APK=Path('app/build/outputs/apk/release/app-release.apk').resolve()
z=zipfile.ZipFile(APK)
fixture="""<!doctype html><html><body style='background:#243026;margin:0'><iframe id='warzone-game-frame' style='width:100%;height:100vh;border:0' src='/fixture-frame'></iframe><pre id='results'></pre><script>
const results=[];function check(x,n){if(!x)throw Error(n);results.push(n)}
async function run(){while(!frames[0].QuickTowers)await new Promise(r=>setTimeout(r,20));const f=frames[0];let wave=1,selected=0;window.actions=[];
f.QuickTowers={commandWheelControls:()=>Object.fromEntries(['save','music','rewards','build','map','intelligence','t1','t2','t3','t4'].map(k=>[k,{enabled:true,locked:k[0]==='t'&&[1,3,5,8][Number(k[1])-1]>wave,active:k==='t'+(selected+1)}])),closeCommandWheelBuild:()=>true,commandWheelAction:k=>{actions.push(k);return true},report:()=>({})};f.__kalaWarzoneTouch={report:()=>({hudVisible:true}),prepareHeaderMenu:()=>true};
const s=document.createElement('script');s.src='/warzone/ui/command-wheel.js';document.body.append(s);await new Promise(r=>s.onload=r);const w=WarzoneCommandWheel;
await w.invoke('wheel');await w.invoke('menu');check([...document.querySelectorAll('#cw-sectors button')].map(x=>x.dataset.cw).join()==='save,music,rewards','Exactly Save, Music, Rewards');check(document.querySelector('#cw-menu').hidden,'Old rectangular popup hidden');check(!document.querySelector('#cw-wheel').hidden,'Replacement wheel visible');
for(let i=0;i<3;i++){await w.invoke('close');check(w.report().open&&!w.report().menu,'Menu X restores commands '+i);await w.invoke('menu');}
await w.invoke('close');await new Promise(r=>setTimeout(r,240));check(!document.querySelector('[data-cw=t2]').classList.contains('cw-available'),'T2 locked at wave 1');
for(const [v,t]of [[3,'t2'],[5,'t3'],[8,'t4']]){wave=v;await new Promise(r=>setTimeout(r,240));check(document.querySelector('[data-cw='+t+']').classList.contains('cw-available'),t+' highlights at wave '+v);check(!document.querySelector('[data-cw='+t+']').classList.contains('cw-locked'),t+' unlock detail clears');}
for(const k of ['save','music','rewards']){await w.invoke('menu');await w.invoke(k);check(actions.includes(k),k+' reaches Quick Game adapter');}
await w.invoke('wheel');await w.invoke('menu');check(w.handleBack()&&w.report().open&&!w.report().menu,'Android Back restores commands');
await w.invoke('menu');document.querySelector('#results').textContent=JSON.stringify({passed:true,checks:results});fetch('/result',{method:'POST',body:JSON.stringify({passed:true,checks:results})});}
run().catch(e=>{document.querySelector('#results').textContent=JSON.stringify({passed:false,error:String(e),checks:results});fetch('/result',{method:'POST',body:JSON.stringify({passed:false,error:String(e),checks:results})});});</script></body></html>"""
class H(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_POST(self):
  (Q/'component-results.json').write_bytes(self.rfile.read(int(self.headers['Content-Length'])));self.send_response(200);self.end_headers()
 def do_GET(self):
  path=self.path.split('?')[0]
  if path=='/':b=fixture.encode();typ='text/html'
  elif path=='/fixture-frame':b=b'<html><body><div id="quick-towers-header"><span id="quick-towers-summary">Level 1/100</span></div><script>window.QuickTowers={};</script></body></html>';typ='text/html'
  else:
   try:b=z.read('assets'+path);typ='text/css' if path.endswith('.css') else 'text/javascript' if path.endswith('.js') else 'image/svg+xml' if path.endswith('.svg') else 'image/png'
   except KeyError:self.send_error(404);return
  self.send_response(200);self.send_header('Content-Type',typ);self.end_headers();self.wfile.write(b)
server=http.server.ThreadingHTTPServer(('127.0.0.1',8768),H);threading.Thread(target=server.serve_forever,daemon=True).start()
cmd=['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--user-data-dir='+str((Q/'chrome-profile').resolve()),'--window-size=1400,650','--virtual-time-budget=6000','--screenshot='+str((Q/'menu-component.png').resolve()),'--dump-dom','http://127.0.0.1:8768/']
r=subprocess.run(cmd,capture_output=True,timeout=35);(Q/'component-dom.html').write_bytes(r.stdout)
server.shutdown();print((Q/'component-results.json').read_text());assert json.loads((Q/'component-results.json').read_text())['passed']
