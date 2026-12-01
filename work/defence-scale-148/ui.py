from pathlib import Path
import runpy,sys,json
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
h=runpy.run_path(str(R/'work/startup-143/qa.py'))
if sys.argv[1]=='labels':print(json.dumps(h['labels']()))
elif sys.argv[1]=='tap':h['tap_label'](sys.argv[2])
elif sys.argv[1]=='screen':(Q/(sys.argv[2]+'.png')).write_bytes(h['adb']('exec-out','screencap','-p'))
