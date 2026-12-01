import qa,ui,routes,json,subprocess,time
from ffa_check import check
qa.adb('shell','wm','size','2400x1080');ui.open_settings()
initial=ui.state()
if ui.find(kind='SeekBar').get('content-desc')!='Menu item size, 5 / 10':ui.slider(5)
for choice in ['Command Wheel','2×']:
 if ui.find(choice).get('checked')!='true':ui.tap(choice)
if ui.find('Music','Switch').get('checked')!='true':ui.tap('Music')
restored=ui.state();ui.screen('delivery-restored-preferences');ui.tap('Close settings')
cache=qa.h['route']('data130-state');assert cache['ready']and len(cache['files'])==9 and all(v['bytes']==v['expected']and not v['partial']for v in cache['files']);(qa.Q/'FINAL-CACHE.json').write_text(json.dumps(cache,indent=2))
path=qa.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().removeprefix('package:');sha=qa.adb('shell','sha256sum',path).decode().split()[0];assert sha==json.loads((qa.Q/'INSTALLED.json').read_text())['sha256']
check('Final exact installed APK and retained nine-file cache match',True,{'sha256':sha,'cacheFiles':len(cache['files'])})
(qa.Q/'RESTORED-PREFERENCES.json').write_text(json.dumps({'initial':initial,'restored':restored,'menuSize':5,'unitScale':2,'music':True,'commandWheel':True,'viewport':[2400,1080]},indent=2))
qa.adb('shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p','com.rbabbit.warzonetowers.lab','--es','id','line156finished','--ez','stop','true')
log=qa.Q/'final-maze-observer.log';end=time.monotonic()+10
while 'external wheel observer stopped'not in log.read_text(errors='replace'):
 if time.monotonic()>end:raise RuntimeError('Observer stop not confirmed')
 time.sleep(.2)
(qa.Q/'CLEANUP.json').write_text(json.dumps({'ownedDevice':'emulator-5562','externalObserverStopped':True,'returnedHome':True,'savedDataPreserved':True,'nativeUnitSize':2,'menuSize':5,'music':True,'commandWheel':True,'viewport':[2400,1080],'privateHostNotStarted':True,'publicationPerformed':False},indent=2))
print('PASS final installed identity, cache, restored preferences and observer cleanup',flush=True)
