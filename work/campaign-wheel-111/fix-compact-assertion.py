from pathlib import Path
p=Path('work/campaign-wheel-111/compact-final-save.py');s=p.read_text();s=s.replace("ui.adb('shell','wm','size','1280x720');wait(lambda s:s['wheel']['viewport'][0]<1000)","ui.adb('shell','wm','size','1280x720');wait(lambda s:s['wheel']['viewport'][0]<1200)\nmainwheel();tap('#cw-sectors [data-cw=patrol]');mainwheel();tap('#cw-sectors [data-cw=combat]')")
p.write_text(s)
