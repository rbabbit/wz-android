"""Focused native-clearance checks, serial device use and one fresh engine per mode."""
from pathlib import Path
import subprocess,json,sys,time
Q=Path(__file__).resolve().parent;R=Q.parents[1];ADB='C:/Users/punke/AppData/Local/Android/Sdk/platform-tools/adb.exe'
sha=json.loads((Q/'INSTALLED.json').read_text())['sha256'];p=Q/'FINAL-MODES.json';rows=json.loads(p.read_text())if p.exists()else{}
for requested in sys.argv[1:]:
 mode='mp' if requested=='mp-return' else requested
 host=None;log=None
 try:
  if mode=='mp':
   log=(Q/'private-mp-host.log').open('wb');host=subprocess.Popen([sys.executable,str(R/'work/build-grid-153/host.py')],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
   end=time.monotonic()+40
   while '"hostReady": true' not in (Q/'private-mp-host.log').read_text(errors='replace'):
    if host.poll()is not None or time.monotonic()>end:raise RuntimeError('Private host startup failed')
    time.sleep(.2)
  if mode in ['quick','maze']:subprocess.run([ADB,'-s','emulator-5562','shell','wm','size','1280x720'],check=True)
  else:subprocess.run([ADB,'-s','emulator-5562','shell','wm','size','2400x1080'],check=True)
  print('Starting focused '+mode,flush=True)
  subprocess.run([sys.executable,str(Q/'run-mode.py'),mode,'--launch-only'],cwd=R,check=True)
  args=['mp-return.py']if requested=='mp-return'else ['space-tier.py',mode]if mode in ['quick','maze']else['space-shared.py',mode+'-final']
  result=subprocess.run([sys.executable,str(Q/args[0]),*args[1:]],cwd=R)
  rows[requested]={'passed':result.returncode==0,'apkSha256':sha};p.write_text(json.dumps(rows,indent=2))
  if result.returncode:sys.exit(result.returncode)
  print('Finished focused '+mode,flush=True)
 finally:
  if host is not None and host.poll()is None:host.communicate(input=b'stop\n',timeout=15)
  if log is not None:log.close()
