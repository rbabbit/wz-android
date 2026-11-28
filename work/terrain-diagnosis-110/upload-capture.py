import sys,json
from pathlib import Path
sys.path.insert(0,'work/quick-services-109');import live109 as l
q=Path('work/terrain-diagnosis-110')
d=l.evaluate("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({control:window.__compressionControl,uploads:g.__uploads,logs:g.errorLog,called:g.Module?.calledRun});})()")
(q/'uncompressed-control.json').write_text(json.dumps(d,indent=2))
print('control',d.get('control'),'called',d.get('called'))
for u in d.get('uploads',[]):print(u['name'],u['args'][:8],u['err'])
