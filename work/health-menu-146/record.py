from pathlib import Path
import json,hashlib,shutil
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
b=json.loads((Q/'BUILD-r4.json').read_text())
target=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.146-Health-Menu-Test.apk')
if target.exists():raise RuntimeError('Preserve earlier delivery')
shutil.copy2(b['candidate'],target)
sha=hashlib.sha256(target.read_bytes()).hexdigest();assert sha==b['sha256']
target.with_suffix('.apk.sha256').write_text(sha+'  '+target.name+'\n')
v={'apkSHA256':sha,'device':'owned emulator-5562 only','passed':[
 'Four engine variants linked with retained 145 scales/gameplay objects',
 'Actual shared pulse header: medium/low entry, two-second expiry, no same-band extension, recovery, band boundaries and uint32 clock wrap',
 'Reload rendering function identical to 145 in offline and multiplayer source',
 'Browser computed selected research contrast: light title/details 13.26:1, orange cost 7.78:1',
 'Isolated actual MP menu action: switch state, close and reopen',
 'Changed JavaScript syntax and native package table/export integration checks',
 'Android release compilation and retained direct signer',
 'r3 exact APK: Home settings visible, saved health switch ON retained after reopening, switched OFF again',
 'r3 exact APK: normal EMAG FFA reached textured battlefield with unchanged enlarged units and no persistent healthy bars'],
 'limits':[
 'No live combat timing or full multiplayer/mode regression run',
 'In-game Help toggle not verified in a real MP session; MP menu test uses a browser fixture with a stub settings bridge',
 'Native FFA accessibility inventory intermittently returned null roots; visual inspection/physical touch was used; this is fixture behavior, not a product defect claim',
 'r4 changes only consistent health-band color calculation relative to r3; its complete battlefield journey was not repeated'],
 'published':False,'phoneOrOtherEmulatorsTouched':False,'unitSizesChanged':False,'weaponReloadFunctionChanged':False}
(Q/'VERIFICATION.json').write_text(json.dumps(v,indent=2))
b.update(candidate=str(target),versionName='0.99.146-health-menu-test',healthDefault='Timed medium/low alerts for two seconds',alwaysHealthSetting='Home Settings and in-game Help & controls; saved, live during game',unitScalesRetained=True,reloadRenderingRetained=True,verification='work/health-menu-146/VERIFICATION.json',source='C:/timerApp/releases/0.99.146-local/Warzone-2100-Android-0.99.146-Health-Menu-Test-Source.zip')
(Q/'DELIVERY.json').write_text(json.dumps(b,indent=2));print(json.dumps(b),flush=True)
