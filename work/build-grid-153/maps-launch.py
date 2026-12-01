"""Normal downloaded-map launch; reversible owned-emulator ad-access fixture only."""
import qa,routes,json,time,subprocess
routes.home();routes.tap('FFA');routes.tap('MAPS')
end=time.monotonic()+40
while time.monotonic()<end:
 s=routes.state()
 if s.get('selectedMapId')and any(x in routes.labels()for x in ['PLAY','DOWNLOAD & PLAY','WATCH AD TO PLAY TODAY']):break
 time.sleep(.2)
else:raise RuntimeError('Downloaded map catalogue did not become ready')
fixture={'map':s['selectedMapId'],'name':s['selectedMapName'],'adAccessFixture':False}
if 'WATCH AD TO PLAY TODAY'in routes.labels():
 path='/sdcard/Android/data/com.rbabbit.warzonetowers.lab/files/map-access-before117.json'
 if subprocess.run([qa.h['ADB'],'-s','emulator-5562','shell','test','-f',path],capture_output=True).returncode==0:
  retained=path+'.retained153-'+str(time.time_ns());qa.adb('shell','mv',path,retained);fixture['previousQaBackupPreserved']=retained
 result=qa.h['route']('grant-maps');assert'probeError'not in result,result
 fixture['adAccessFixture']=True
 (qa.Q/'MAPS-ACCESS.json').write_text(json.dumps(fixture,indent=2))
labels=routes.labels();routes.tap('PLAY'if'PLAY'in labels else'DOWNLOAD & PLAY')
qa.wait('!!window.__warzoneCommands?.report()?.snapshot',150)
(qa.Q/'MAPS-ACCESS.json').write_text(json.dumps(fixture,indent=2))
print('Normal downloaded native map available: '+fixture['name'],flush=True)
