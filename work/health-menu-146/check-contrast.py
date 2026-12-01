from pathlib import Path
import subprocess,json,re
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
styles=[R/'app/src/main/assets/warzone/ui/towers-research.css',R/'app/src/main/assets/warzone/ui/command-wheel.css']
html='<!doctype html><html data-command-ui="wheel"><head>'+''.join('<link rel="stylesheet" href="'+p.as_uri()+'">' for p in styles)+'</head><body class="wt-towers-polished"><section id="blocknight-research-shell" class="wt-towers-research"><button class="bn-tech-card selected" id="row"><span class="bn-tech-copy"><strong id="title">Fuel Injection Engine Mk3</strong><small id="detail">VEHICLES · 4,800 RESEARCH PTS</small></span><span class="bn-tech-ready"><b>READY</b><small id="cost">POWER 150</small></span></button></section><pre id="result"></pre><script>result.textContent=JSON.stringify(Object.fromEntries(["row","title","detail","cost"].map(id=>{const s=getComputedStyle(document.getElementById(id));return[id,{color:s.color,background:s.backgroundColor}]})));</script></body></html>'
p=Q/'contrast.html';p.write_text(html,encoding='utf-8')
with (Q/'chrome.log').open('w') as errors:
 result=subprocess.check_output(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless','--disable-gpu','--no-first-run','--no-default-browser-check','--user-data-dir='+str(Q/'chrome-profile'),'--dump-dom',p.as_uri()],stderr=errors,text=True,timeout=35)
data=json.loads(re.search(r'<pre id="result">(.*?)</pre>',result)[1])
def lum(color):
 v=[int(x)/255 for x in re.findall(r'\d+',color)[:3]]
 v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v]
 return sum(a*b for a,b in zip(v,[.2126,.7152,.0722]))
bg=lum(data['row']['background'])
for name in ['title','detail','cost']:
 fg=lum(data[name]['color']);ratio=(max(bg,fg)+.05)/(min(bg,fg)+.05)
 data[name]['contrast']=ratio
 assert ratio>=4.5,(name,ratio)
(Q/'CONTRAST.json').write_text(json.dumps(data,indent=2));print(json.dumps(data))
