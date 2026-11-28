import sys,time,json
from pathlib import Path
sys.path.insert(0,'work/quick-services-109');import live109 as l
sys.path.insert(0,'qa/war-table-09985');import ui
q=Path('work/terrain-diagnosis-110');ui.OUT=q
for mode in ['ground','lightmap','shadow','decal']:
 print(l.evaluate("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;g.__shadeTest.mode="+json.dumps(mode)+";g.__shadeTest.programs=new WeakMap();return true;})()"),flush=True)
 ui.shot(mode)
 print(l.evaluate("JSON.stringify(document.getElementById('warzone-game-frame').contentWindow.__shadeTest.errors)"),flush=True)
