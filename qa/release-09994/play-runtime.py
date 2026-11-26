import check94 as q,time,json,subprocess,zipfile,hashlib
O=q.Path('C:/timerApp/releases/0.99.94');apks=O/'Warzone-2100-Android-0.99.94-local.apks'
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
print(q.adb('shell','pm','uninstall','-k','com.rbabbit.warzonetowers.lab').decode(),flush=True)
q.adb('reboot');q.adb('wait-for-device',timeout=45);end=time.monotonic()+60
while q.adb('shell','getprop','sys.boot_completed').strip()!=b'1':
 if time.monotonic()>end:raise RuntimeError('Boot timeout')
 time.sleep(1)
args=['C:/Program Files/Android/Android Studio/jbr/bin/java.exe','-Xmx2g','-jar','C:/timerApp/warzone-pad-94149414/bundletool-all-1.18.3.jar','install-apks','--apks='+str(apks),'--adb='+q.ui.ADB,'--device-id=emulator-5562']
p=subprocess.run(args,capture_output=True,text=True,timeout=180);(q.OUT/'play-install.txt').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
paths=[x.split('package:',1)[1] for x in q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().splitlines() if x.startswith('package:')];assert len(paths)>2
installed=[]
with zipfile.ZipFile(apks) as z:
 for path in paths:
  size=int(q.adb('shell','stat','-c','%s',path).decode().strip());sha=q.adb('shell','sha256sum',path).decode().split()[0];found=None
  for e in z.infolist():
   if e.filename.endswith('.apk') and e.file_size==size:
    with z.open(e) as f:h=hashlib.file_digest(f,'sha256').hexdigest()
    if h==sha:found=e.filename;break
  assert found,path
  installed.append({'devicePath':path,'generatedAPK':found,'bytes':size,'sha256':sha})
assert any('warzone_data' in x['generatedAPK'] for x in installed)
q.home();q.shot('play-home');q.ui.tap('Maze Escort');q.ui.wait('THE RECOVERED KEY');q.ui.tap('CONTINUE');q.ui.wait('Begin Escort',75);q.shot('play-maze-briefing')
pid=q.adb('shell','pidof','com.rbabbit.warzonetowers.lab').decode().strip().split()[0]
logs=q.adb('logcat','-d','--pid='+pid,'-s','MazeNarration:I','*:S').decode();assert 'start 1/briefing' in logs
q.adb('shell','input','keyevent','3');q.adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity');q.ui.wait('Begin Escort',15)
q.ui.tap('Begin Escort');q.ui.wait('Convoy',12);q.shot('play-maze-game');q.ui.back();q.ui.wait('Return to Maze Escort',12);q.ui.tap('Return');q.ui.wait('THE RECOVERED KEY',25);q.ui.back();q.ui.wait('Home, Warzone',15)
q.ui.tap('Quick Game');q.ui.wait('levels completed');q.ui.tap('PLAY LEVEL 1');q.ui.wait('Back',75);q.shot('play-quick-game')
q.ui.back();t=q.ui.tree()
if not any('Return to Quick Game' in n.get('text','') for n in t.iter('node')):q.ui.back()
q.ui.wait('Return to Quick Game',12);q.ui.tap('Return');q.ui.wait('levels completed',25);q.shot('play-quick-returned')
pid=q.adb('shell','pidof','com.rbabbit.warzonetowers.lab').decode().strip().split()[0]
errors=q.adb('logcat','-d','--pid='+pid,'-s','AndroidRuntime:E','*:S').decode();assert 'FATAL EXCEPTION' not in errors
with (O/'Warzone-2100-Android-0.99.94-GooglePlay.aab').open('rb') as f:aabsha=hashlib.file_digest(f,'sha256').hexdigest()
(q.OUT/'play-runtime.json').write_text(json.dumps({'passed':True,'aabSHA256':aabsha,'installedSplits':installed,'installTimePackPresent':True,'mazeNativeGameplay':True,'mazeNarrationStarted':True,'backgroundReturn':True,'quickGameNativeGameplay':True,'navigationRestored':True,'appFatalExceptions':False,'seeded':False,'fixtureSigner':'Existing emulator signer for generated splits. Delivery AAB retains publisher upload signature.','playStoreServerOrAccountsTested':False},indent=2));print('PASS actual AAB split-install and native gameplay',flush=True)
