import sys,json
from pathlib import Path
sys.path.insert(0,'work/quick-services-109');import live109 as l
q=Path('work/terrain-diagnosis-110')
d=l.evaluate("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({diag:g.__terrainDiag,terrain:g.WarzoneTerrain.report(),snapshot:g.QuickTowers.report().snapshot,logs:g.errorLog})})()")
(q/'capture.json').write_text(json.dumps(d,indent=2))
if d:
 for i,p in enumerate(d.get('diag',{}).get('programs',[])):
  print(i,p['draws'],p['errors'],p.get('state'),p['uniforms'])
 print('terrain',d.get('terrain'));print('snapshot',d.get('snapshot',{}).get('gameTime') if d.get('snapshot') else None)
