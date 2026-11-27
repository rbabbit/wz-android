import check97 as q,json,time
r=json.loads((q.O/'native-combat-repair.json').read_text());p=r['points'][0];sx=2400/r['host'][0];sy=1080/r['host'][1]
q.ui.tap('Open command wheel');q.ui.tap('Patrol');q.ui.wait('PATROL');q.shot('patrol-target');q.adb('shell','input','tap',str(round(p['x']*sx)),str(round(p['y']*sy)));end=time.monotonic()+15
while time.monotonic()<end:
 a=q.evaluate("(()=>{const g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({units:g.__warzoneCommands.report().snapshot.selectedUnits,touch:g.__kalaWarzoneTouch.report(),packet:JSON.parse((g.LaunchedModule||g.Module).FS.readFile('/tmp/warzone-combat-selection-v89.json',{encoding:'utf8'}))});})()")
 if a.get('packet',{}).get('patrol',{}).get('count',0)>0:break
 time.sleep(.2)
(q.O/'patrol-native.json').write_text(json.dumps(a,indent=2));print({'patrol':a['packet'].get('patrol'),'units':a['units']},flush=True);q.ui.tap('Stop');end=time.monotonic()+10
while time.monotonic()<end:
 b=q.evaluate("(()=>{const g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({units:g.__warzoneCommands.report().snapshot.selectedUnits,touch:g.__kalaWarzoneTouch.report()});})()")
 if b['touch']['stopAcks']>0:break
 time.sleep(.2)
(q.O/'stop-native.json').write_text(json.dumps(b,indent=2));q.shot('native-stop');print({'stopAcks':b['touch']['stopAcks'],'ids':b['touch']['stoppedUnitIds'],'units':b['units']},flush=True)
