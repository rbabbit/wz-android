from pathlib import Path
import subprocess,json,re
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
s=(R/'app/src/main/assets/multiplayer/session.js').read_text();start=s.index("  if(action==='help'){");end=s.index("  if(action!=='music')",start);block=s[start:end]
script='''const byId=id=>document.getElementById(id);let saved=false;
const w={WarzoneHealthBars:{always:()=>saved,setAlways:v=>saved=v},__kalaWarzoneTouch:{setHeaderMenuState(){},closeHelp(){byId('warzone-towers-help-overlay').hidden=true;}}};const child=()=>w;
function open(){const action='help',commands=null,research=null;'''+block+'''}
open();const overlay=byId('warzone-towers-help-overlay'),button=overlay.querySelector('[data-health-bars]');
const before=button.getAttribute('aria-pressed');button.click();const after=button.getAttribute('aria-pressed');
overlay.querySelector('.wt-help-close').click();const closed=getComputedStyle(overlay).display==='none';open();const reopened=!overlay.hidden&&button.getAttribute('aria-pressed')==='true';
document.getElementById('result').textContent=JSON.stringify({before,after,saved,closed,reopened});'''
p=Q/'mp-menu.html';p.write_text('<!doctype html><body><pre id="result"></pre><script>'+script+'</script></body>')
with (Q/'mp-menu-chrome.log').open('w') as errors:
 text=subprocess.check_output(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless','--disable-gpu','--no-first-run','--no-default-browser-check','--user-data-dir='+str(Q/'chrome-profile-mp'),'--dump-dom',p.as_uri()],stderr=errors,text=True,timeout=35)
data=json.loads(re.search(r'<pre id="result">(.*?)</pre>',text)[1]);assert data==dict(before='false',after='true',saved=True,closed=True,reopened=True),data
(Q/'MP-MENU.json').write_text(json.dumps(data,indent=2));print(json.dumps(data))
