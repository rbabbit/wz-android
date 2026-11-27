import sys,time,json,subprocess
from pathlib import Path
root=Path.cwd();p=root/'qa/menu-fixes-09989';sys.path.insert(0,str(root/'qa/war-table-09985'));import ui
start=time.monotonic()
try:
 for args,name in [(('shell','dumpsys','activity','lastanr'),'last-anr.txt'),(('logcat','-d','-t','700'),'recovery-log.txt')]:
  try:(p/name).write_bytes(ui.adb(*args,timeout=12))
  except Exception as e:print(type(e).__name__,flush=True)
 text=(p/'last-anr.txt').read_text(errors='replace');print(text[:12000],flush=True)
 ui.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab',timeout=10)
 print(ui.adb('shell','wm','size',timeout=8).decode());print(ui.adb('shell','wm','density',timeout=8).decode())
 print(ui.adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity',timeout=15).decode(),flush=True)
finally:
 budget=json.loads((p/'test-budget.json').read_text());budget['stages'].append({'name':'display-ANR-diagnosis-recovery','seconds':time.monotonic()-start});budget['usedSeconds']=sum(s['seconds'] for s in budget['stages']);(p/'test-budget.json').write_text(json.dumps(budget,indent=2))
