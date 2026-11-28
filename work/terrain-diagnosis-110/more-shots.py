import sys,json
from pathlib import Path
sys.path.insert(0,'work/quick-services-109');import live109 as l
sys.path.insert(0,'qa/war-table-09985');import ui
from PIL import Image
q=Path('work/terrain-diagnosis-110');ui.OUT=q
for mode in ['sample','size','weights','layer']:
 l.evaluate("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;g.__shadeTest.mode="+json.dumps(mode)+";g.__shadeTest.programs=new WeakMap();return true;})()")
 ui.shot(mode)
 im=Image.open(q/(mode+'.png'));print(mode,im.getpixel((1800,500)),flush=True)
