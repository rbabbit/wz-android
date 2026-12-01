from pathlib import Path
import json,hashlib,shutil
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
b=json.loads((Q/'BUILD-r2.json').read_text())
target=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.145-Unit-Size-Test.apk')
if target.exists():raise RuntimeError('Preserve earlier delivery')
shutil.copy2(b['candidate'],target)
sha=hashlib.sha256(target.read_bytes()).hexdigest()
if sha!=b['sha256']:raise RuntimeError('Delivery copy differs')
target.with_suffix('.apk.sha256').write_text(sha+'  '+target.name+'\n')
verification={
 'apkSHA256':sha,'device':'owned emulator-5562 only','preparedFixture':'Retained installed 0.99.144 app/cache updated in place; normal new EMAG FFA. No seeded units or research.',
 'passed':['Four native engine variants compiled/linked','Maze retained engine reconstructed byte-for-byte before renderer changes','Native package tables and Module exports preserved','Android release build and retained direct signing certificate','Language/settings bridge JS syntax','Exact delivered APK installed over retained real app','Settings shows 1x–5x with 3x selected by default','Normal EMAG FFA reached visible textured battlefield with enlarged starting units and ordinary structures'],
 'limited':['Campaign reached its original introduction video; full mission not checked','A physical FFA unit tap did not establish selection or a visible health bar; compact health bars remain visually unverified','Other size choices have source/build coverage; no all-scale gameplay comparison','Towers/Quick/Survival, Maze, MP, Maps, Challenge and Duel have native/package integration coverage, not new live gameplay checks','No production, movement, combat or multiplayer regression certification'],
 'published':False,'phoneAndOtherEmulatorsTouched':False}
(Q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))
b.update(candidate=str(target),versionName='0.99.145-unit-size-test',defaultUnitVisualScale=3,availableScales=[1,2,3,4,5],health='Fixed-width tiny native health bars on selected/damaged visible units; runtime appearance unverified',verification='work/unit-visuals-145/VERIFICATION.json',source='C:/timerApp/releases/0.99.145-local/Warzone-2100-Android-0.99.145-Unit-Size-Test-Source.zip')
(Q/'DELIVERY.json').write_text(json.dumps(b,indent=2));print(json.dumps(b),flush=True)
