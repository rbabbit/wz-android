from pathlib import Path
import sys,json,datetime
Q=Path(__file__).resolve().parent;R=Q.parents[1]
sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.OUT=Q;raw=ui.adb
end=datetime.datetime.fromisoformat(json.loads((Q/'budget-resume.json').read_text())['hardStopUtc'])
def adb(*args,**kw):
 if datetime.datetime.now(datetime.timezone.utc)>=end:raise RuntimeError('Ten-minute correction verification cap reached')
 return raw(*args,**kw)
ui.adb=adb
