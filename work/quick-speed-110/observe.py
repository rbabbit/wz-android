import sys,json,time
from pathlib import Path
sys.path.insert(0,'work/quick-services-109');import live109 as l
sys.path.insert(0,'qa/war-table-09985');import ui
ui.OUT=Path('work/quick-speed-110')
if len(sys.argv)>1:
 print(l.evaluate(Path(sys.argv[1]).read_text() if Path(sys.argv[1]).is_file() else sys.argv[1]))
else:
 print(l.evaluate("(()=>{let g=document.getElementById('warzone-game-frame')?.contentWindow||window;return JSON.stringify({q:g.QuickTowers?.report(),wheel:window.WarzoneCommandWheel?.report(),text:document.body.innerText.slice(-1800)});})()"))
