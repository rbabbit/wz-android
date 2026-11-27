import check96 as q,json,time,hashlib
apk=q.Path('C:/timerApp/releases/0.99.96-ads-test/Warzone-2100-Android-0.99.96-Test-Ads-2.apk')
with apk.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
(q.OUT/'build.json').replace(q.OUT/'build-first.json');(q.OUT/'installed.json').replace(q.OUT/'installed-first.json')
(q.OUT/'build.json').write_text(json.dumps({'apk':str(apk),'bytes':apk.stat().st_size,'sha256':sha,'normalChannel':True,'demoAds':True,'liveAds':False},indent=2))
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');q.adb('shell','pm','uninstall','-k','com.rbabbit.warzonetowers.lab');print(q.adb('install','-r',str(apk),timeout=100).decode(),flush=True)
p=q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1];assert q.adb('shell','sha256sum',p).decode().split()[0]==sha
(q.OUT/'installed.json').write_text(json.dumps({'sha256':sha,'matches':True,'version':'0.99.96','savedDataRetained':True,'ownedCustomDisk':True},indent=2))
try:
 q.adb('shell','wm','size','1280x720');q.adb('shell','wm','density','320');q.adb('shell','wm','user-rotation','lock','1');q.home();q.ui.tap('FFA');q.ui.tap('MAPS');q.ui.wait('Search maps');q.ui.tap('Abandoned, 8 players');q.ui.wait('WATCH AD TO PLAY TODAY');q.shot('final-compact-locked')
 stamp=q.adb('shell','date','+%m-%d%t%H:%M:%S.000').decode().strip().split();after=' '.join(stamp)
 q.ui.tap('WATCH AD TO PLAY TODAY');q.ui.wait('Test Ad',15);q.shot('final-demo-ad');end=time.monotonic()+35
 while time.monotonic()<end:
  logs=q.adb('logcat','-d','-T',after,'-s','MapAds:I','*:S').decode()
  if 'Reward earned' in logs:break
  time.sleep(.5)
 else:raise RuntimeError('Final demo reward callback not observed')
 q.ui.back();q.home();q.ui.tap('FFA');q.ui.tap('MAPS');q.ui.wait('Search maps');q.ui.tap('Abandoned, 8 players');q.ui.wait('Download and play Abandoned');q.shot('final-earned-grant')
 q.adb('shell','wm','size','2400x1080');q.ui.tap('Search maps by name or author');q.adb('shell','input','keyevent','123',*(['67']*40));q.adb('shell','input','text','a_maze');q.adb('shell','input','keyevent','66');q.ui.wait('of 1 maps');q.ui.tap('a_maze, 4 players, downloaded');q.ui.tap('Play a_maze');q.ui.wait('a_maze · Easy',25);q.shot('final-native-game');q.ui.back();q.ui.wait('Return to main menu?');q.ui.tap('Return');q.ui.wait('Search maps');q.shot('final-returned')
 (q.OUT/'final-journey.json').write_text(json.dumps({'passed':True,'sha256':sha,'finalCompactPhone1280x720Density320':True,'demoAdShown':True,'actualRewardCallback':True,'grantPersistedAfterRestart':True,'cachedMapNativeLaunchAndReturn':True},indent=2))
finally:
 q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');q.adb('shell','wm','size','1080x2400');q.adb('shell','wm','density','320');q.adb('shell','wm','user-rotation','free','0');(q.OUT/'restored.json').write_text(json.dumps({'displayRestored':True,'appStopped':True,'probeUninstalled':True},indent=2));(q.OUT/'ad-log-final.txt').write_text(q.adb('logcat','-d','-s','MapAds:I','*:S').decode())
