import subprocess,time,runpy,json
from pathlib import Path
h=runpy.run_path('work/startup-143/qa.py');q=Path('work/line-build-156')
r=h['adb']('shell','cat','/proc/meminfo').decode();(q/'emulator-memory-before-restart.txt').write_text(r)
h['adb']('reboot')
start=time.monotonic()
while time.monotonic()-start<100:
 try:
  if h['adb']('shell','getprop','sys.boot_completed',timeout=5).strip()==b'1':break
 except Exception:pass
 time.sleep(.5)
else:raise RuntimeError('Owned emulator did not finish restart')
print('Owned5562 restarted with existing userdata intact',flush=True)
