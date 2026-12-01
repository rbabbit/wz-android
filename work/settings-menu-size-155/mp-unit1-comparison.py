import subprocess,sys,time,json,qa
subprocess.run([sys.executable,str(qa.Q/'run-mode.py'),'mp','--launch-only'],check=True)
qa.wait('parent.PcMultiplayerSession.phase==="game"&&parent.document.querySelector("#loading-cover").hidden',90)
samples=[];end=time.monotonic()+75
while time.monotonic()<end:
    active=qa.h['route']('mp-state').get('sessionActive');sample={'at':time.time(),'sessionActive':active}
    if active:sample.update(qa.evaluate('({gameTime:__warzoneCommands.report().snapshot.gameTime,previews:WarzoneUnitPreviews.report().cached,unit:WarzoneLanguageAndroid.unitVisualScale(),buildOpen:__warzoneCommands.report().buildOpen})'))
    samples.append(sample)
    if not active:break
    time.sleep(2)
record={'normalWorldSize':1,'menuSize':5,'buildOpenedDuringComparison':False,'samples':samples,'survived75Seconds':bool(samples[-1]['sessionActive'])and time.monotonic()>=end}
(qa.Q/'MP-UNIT1-COMPARISON.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
if record['survived75Seconds']:subprocess.run([sys.executable,str(qa.Q/'game-check.py'),'mp','5','--unit1'],check=True)
