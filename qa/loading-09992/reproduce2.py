import sys,time,json
from pathlib import Path
R=Path.cwd();Q=R/'qa/loading-09992';sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.OUT=Q;t=time.monotonic()
try:
 ui.tap('Begin Escort');time.sleep(1);(Q/'before-loading.png').write_bytes(ui.adb('exec-out','screencap','-p'));ui.wait('Start escort',70);ui.back();ui.wait('Return to Maze Escort',12);ui.shot('before-return');ui.tap('Cancel');ui.back();ui.wait('Return to Maze Escort');ui.tap('Return');ui.wait('THE RECOVERED KEY',25)
finally:
 p=Q/'audit-time.json';v=json.loads(p.read_text());v['seconds']+=time.monotonic()-t;v['fixtureCorrection']='Continue opens a mission briefing; explicitly used Begin Escort';p.write_text(json.dumps(v))
