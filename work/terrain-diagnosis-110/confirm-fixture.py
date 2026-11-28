import sys,time,json,hashlib
from pathlib import Path
sys.path.insert(0,'work/quick-services-109');import live109 as l
sys.path.insert(0,'qa/war-table-09985');import ui
q=Path('work/terrain-diagnosis-110');ui.OUT=q
end=time.monotonic()+65
while time.monotonic()<end:
 try:
  d=l.evaluate("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,m=g.Module;if(!g.QuickTowers?.report().snapshot)return JSON.stringify({ready:false});return JSON.stringify({ready:true,compression:m.FS.readFile(m.WZVAL_configDirPath+'/config',{encoding:'utf8'}).match(/textureCompression=./)[0],args:m.arguments,time:g.QuickTowers.report().snapshot.gameTime});})()")
  if d and d.get('ready'):break
 except Exception:pass
 time.sleep(1)
else:raise RuntimeError('Native snapshot did not arrive')
(q/'normal-apk-uncompressed-result.json').write_text(json.dumps(d,indent=2));ui.shot('normal-apk-fixture-corrected');print(d,flush=True)
