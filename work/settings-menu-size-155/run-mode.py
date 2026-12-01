"""One engine per app process on the retained owned emulator; never reset data."""
from pathlib import Path
import subprocess,sys,time,json
Q=Path(__file__).resolve().parent;R=Q.parents[1]
ADB='C:/Users/punke/AppData/Local/Android/Sdk/platform-tools/adb.exe'
mode=sys.argv[1];log=Q/('final-'+mode+'-observer.log')
subprocess.run([ADB,'-s','emulator-5562','shell','am','force-stop','com.rbabbit.warzonetowers.lab'],check=True,stdout=subprocess.DEVNULL)
with log.open('wb')as stream:
 probe=subprocess.Popen([ADB,'-s','emulator-5562','shell','am','instrument','-w','com.rbabbit.commandwheelprobe09997/.WheelProbe'],stdout=stream,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 end=time.monotonic()+35
 while time.monotonic()<end:
  if 'INSTRUMENTATION_STATUS_CODE: 1' in log.read_text(errors='replace'):break
  if probe.poll()is not None:raise RuntimeError('External observer did not start: '+log.read_text(errors='replace'))
  time.sleep(.2)
 else:raise RuntimeError('External observer startup ceiling reached')
 print(mode+' fresh app process; retained data unchanged',flush=True)
 checks=[] if '--launch-only' in sys.argv else [['mp-finish.py']]if mode=='mp' and '--return-only' in sys.argv else ([['quick.py'],['quick-place.py']] if mode=='quick' else [['maze.py'],['maze-place.py']]if mode=='maze' else [['smoke.py',mode],['place.py','mp-final'],['mp-finish.py']]if mode=='mp'else [['shared.py','towers-final'],['place.py','towers-final']]if mode=='towers'else [['smoke.py',mode]])
 try:
  for args in [(['maps-launch.py']if mode=='maps'else['mp-start.py']if mode=='mp'else['launch.py',mode]),*checks]:
   result=subprocess.run([sys.executable,str(Q/args[0]),*args[1:]],cwd=R)
   if result.returncode:sys.exit(result.returncode)
 finally:
  if mode=='maps':subprocess.run([sys.executable,str(Q/'maps-restore.py')],cwd=R,check=True)
 print(mode+' exact delivery APK mode check complete',flush=True)
