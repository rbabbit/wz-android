from pathlib import Path
import subprocess,json,sys,time
Q=Path(__file__).resolve().parent;record=Q/'FINAL-MODES.json'
rows=json.loads(record.read_text())if record.exists()else{}
for mode in [value for value in sys.argv[1:]if not value.startswith('--')]:
 print('Checking '+mode,flush=True)
 host=None;hostLog=None
 try:
  if mode=='mp':
   hostLog=(Q/'mp-final-host.log').open('wb')
   host=subprocess.Popen([sys.executable,str(Q/'host.py')],stdin=subprocess.PIPE,stdout=hostLog,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
   end=time.monotonic()+40
   while time.monotonic()<end:
    if '"hostReady": true' in (Q/'mp-final-host.log').read_text(errors='replace'):break
    if host.poll()is not None:raise RuntimeError('Private MP host exited')
    time.sleep(.2)
   else:raise RuntimeError('Private MP host startup ceiling reached')
  result=subprocess.run([sys.executable,str(Q/'run-mode.py'),mode,*(['--return-only']if '--return-only'in sys.argv else[])])
 finally:
  if host is not None and host.poll()is None:host.communicate(input=b'stop\n',timeout=15)
  if hostLog is not None:hostLog.close()
 rows[mode]={'scriptPassed':result.returncode==0,'apkSha256':json.loads((Q/'INSTALLED.json').read_text())['sha256']}
 if '--return-only'in sys.argv:rows[mode]['fixtureRecovery']='Focused resize/Back return; construction and grid already passed on the same APK in the preceding private session.'
 record.write_text(json.dumps(rows,indent=2))
 if result.returncode:sys.exit(result.returncode)
 print('Finished '+mode,flush=True)
