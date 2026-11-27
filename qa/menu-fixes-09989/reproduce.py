import sys,json,time,datetime
from pathlib import Path
root=Path.cwd();sys.path.insert(0,str(root/'qa/war-table-09985'));import ui
ui.OUT=root/'qa/menu-fixes-09989'
budget={'limitSeconds':900,'stages':[],'startedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(ui.OUT/'test-budget.json').write_text(json.dumps(budget,indent=2))
start=time.monotonic()
try:
 print(ui.adb('shell','wm','size').decode());print(ui.adb('shell','wm','density').decode())
 ui.shot('before-home');ui.tap('Check for updates');ui.wait('App updates');ui.shot('before-updates');ui.back()
 ui.tap('Towers');ui.wait('PLAY SURVIVAL');ui.shot('before-towers');ui.tap('Rewards',True);ui.wait('Defences');ui.shot('before-rewards');ui.tap('Defences')
 print(ui.adb('logcat','-b','crash','-d','-t','80').decode(errors='replace'),flush=True)
 ui.shot('before-defences-crash')
finally:
 budget['stages'].append({'name':'reproduction','seconds':time.monotonic()-start});(ui.OUT/'test-budget.json').write_text(json.dumps(budget,indent=2))
