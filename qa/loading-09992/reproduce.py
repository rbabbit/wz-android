import sys,time,json
from pathlib import Path
R=Path.cwd();Q=R/'qa/loading-09992';sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.OUT=Q;t=time.monotonic()
try:
 ui.tap('CONTINUE');(Q/'before-loading.png').write_bytes(ui.adb('exec-out','screencap','-p'));ui.wait('Start escort',70);ui.back();ui.wait('Return to Maze Escort',12);ui.shot('before-return');ui.tap('Cancel');ui.back();ui.wait('Return to Maze Escort');ui.tap('Return');ui.wait('THE RECOVERED KEY',25)
finally:
 (Q/'audit-time.json').write_text(json.dumps({'seconds':time.monotonic()-t+35,'note':'Includes 35 second allowance for initial audit launch and manual review'}))
