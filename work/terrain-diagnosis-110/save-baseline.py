import sys,json
from pathlib import Path
sys.path.insert(0,'work/quick-services-109');import live109 as l
sys.path.insert(0,'qa/war-table-09985');import ui
q=Path('work/terrain-diagnosis-110');ui.OUT=q
d=l.evaluate("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,m=g.Module,gl=m.ctx,x=gl.getExtension('WEBGL_debug_renderer_info');return JSON.stringify({args:m.arguments,renderer:gl.getParameter(x.UNMASKED_RENDERER_WEBGL),config:m.FS.readFile(m.WZVAL_configDirPath+'/config',{encoding:'utf8'}).match(/textureCompression=./),uploads:g.__uploads,snapshot:g.QuickTowers.report().snapshot});})()")
(q/'normal-compression-enabled.json').write_text(json.dumps(d,indent=2));ui.shot('normal-compression-enabled-again')
print('compressed formats',sorted(set(u['args'][2] for u in d['uploads'] if u['name']=='compressedTexImage3D')))
print(l.evaluate("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,m=g.Module,fs=m.FS,p=m.WZVAL_configDirPath+'/config';window.__terrainFixtureFix='pending';fs.writeFile(p,fs.readFile(p,{encoding:'utf8'}).replace(/textureCompression=\\d+/,'textureCompression=0'));fs.syncfs(false,e=>window.__terrainFixtureFix=e?String(e):'saved');return true;})()"))
