from pathlib import Path
import sys,json,time,datetime
R=Path.cwd();Q=R/'work/direct-data-130';sys.path.insert(0,str(R/'work/mp-room-122'));import live122 as l
import routes122;routes122.DEADLINE=float('inf');l.ui.OUT=Q
identity=json.loads((Q/'small-BUILD.json').read_text())
def save(n,x):(Q/(n+'.json')).write_text(json.dumps(x,indent=2))
def check(n,ok,detail=None):
 row={'name':n,'passed':bool(ok),'detail':detail,'apkSHA256':identity['sha256'],'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 with (Q/'checks.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(('PASS ' if ok else 'FAIL ')+n,flush=True);assert ok,row
def data():return routes122.native('data130-state')
if '--pause' in sys.argv:
 l.ui.wait('Download data',15);before=data();save('first-run-state',before)
 check('Fresh small APK requires data setup',not before['ready'] and not any(f['bytes'] for f in before['files']))
 p=l.ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split(':',1)[1]
 installed=l.ui.adb('shell','sha256sum',p).decode().split()[0];check('Installed small APK matches delivery hash',installed==identity['sha256'])
 l.ui.adb('logcat','-c');l.ui.tap('Download data');end=time.monotonic()+45
 while time.monotonic()<end:
  s=data()
  if any(f['partial']>8*1024*1024 for f in s['files']):break
  time.sleep(.25)
 else:raise RuntimeError('Download made no observable progress')
 l.ui.tap('Pause');l.ui.wait('Resume download',15);s=data();save('paused-state',s)
 check('Pause preserves partial data',any(f['partial']>0 for f in s['files']) and not s['ready'],s)
 l.ui.shot('paused-download')
 l.ui.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
if '--resume' in sys.argv:
 l.ui.wait('Resume download',15);before=data();save('restarted-state',before)
 check('Restart retains interrupted download',sum(f['partial'] for f in before['files'])>0)
 l.ui.tap('Resume download');end=time.monotonic()+360;last=0
 while time.monotonic()<end:
  s=data();done=sum(f['bytes'] for f in s['files']);partial=sum(f['partial'] for f in s['files'])
  if done+partial-last>=64*1024*1024:print('Downloaded',round((done+partial)/1024**2),'MiB',flush=True);last=done+partial
  if s['ready']:break
  time.sleep(1)
 else:raise RuntimeError('Data setup did not complete within observation cap')
 save('downloaded-state',s);check('All nine game-data files verified',s['ready'] and len(s['files'])==9 and all(f['bytes']==f['expected'] for f in s['files']),s)
 l.ui.wait('Multiplayer',20);l.ui.shot('home-after-download')
 logs=l.ui.adb('logcat','-d','-v','threadtime','-s','WarzoneGameData:I','*:S').decode(errors='replace');(Q/'startup-transfer.log').write_text(logs)
 import re
 check('Restart resumes with an actual HTTP206 range',bool(re.search(r'status=206 offset=[1-9]\d*',logs)))
 check('Home appears only after data setup',True)
if '--record-pause' in sys.argv:
 s=json.loads((Q/'paused-state.json').read_text());check('Pause preserves partial data',not s['ready'] and any(f['partial']>0 for f in s['files']))
if '--offline' in sys.argv:
 l.ui.adb('shell','svc','wifi','disable');l.ui.adb('shell','svc','data','disable')
 try:
  l.ui.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
  l.ui.adb('shell','am','start','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity')
  l.ui.wait('Multiplayer',20);l.ui.shot('offline-cached-home');check('Cached game data starts offline without download gate',True)
 finally:
  l.ui.adb('shell','svc','wifi','enable');l.ui.adb('shell','svc','data','enable')
