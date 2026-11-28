from pathlib import Path
r=Path.cwd();q=r/'work/home-settings-121'
old=(r/'work/maze-crystal-fixes-120/package120.py').read_text();tail=old[old.index('base = Path('):]
tail=tail.replace('0.99.119-Rewards-Art-Footer-Feedback-Source.zip','0.99.120-Maze-Escort-Crystal-Fixes-Source.zip').replace('5ccdd4a50bd74b12cb22cb61fcb0f045fc865589bb6eaf9b704662bd65b92d8f','54e12c7787560be0b7bc9b6689b7031d309e1a60539ea496fd64955504a66feb')
tail=tail.replace('README-MAZE-CRYSTAL-FIXES-0.99.120.md','README-HOME-SETTINGS-0.99.121.md').replace('docs/qa/MAZE-CRYSTAL-FIXES-0.99.120-2026-11-28.md','docs/qa/HOME-SETTINGS-0.99.121-2026-11-28.md').replace('0.99.120-Maze-Escort-Crystal-Fixes-Test.apk','0.99.121-Home-Settings-Test.apk').replace("out = Path('C:/timerApp/releases/Warzone-2100-Android-0.99.120-Maze-Escort-Crystal-Fixes-Source.zip')","out = Path('C:/timerApp/releases/Warzone-2100-Android-0.99.121-Home-Settings-Source.zip')").replace('0.99.120-maze-escort-crystal-fixes','0.99.121-home-settings').replace("version='0.99.120',versionCode=95000220","version='0.99.121',versionCode=95000221").replace('MAZE-CRYSTAL-120','HOME-SETTINGS-121')
header='''from pathlib import Path
import copy,hashlib,json,shutil,zipfile,datetime
r=Path(__file__).resolve().parents[2];q=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
identity=json.loads((q/'installed-identity.json').read_text());apk_source=q/'final121.apk';assert sha(apk_source)==identity['sha256']
checks=[json.loads(x) for x in (q/'checks.jsonl').read_text().splitlines() if x.strip()];assert len(checks)==16 and all(x['passed'] for x in checks)
stop=json.loads((q/'test-completed.json').read_text());assert stop['focusedChecksStopped'] and stop['originalPreferencesRestored']
assert datetime.datetime.fromisoformat(stop['completedUTC'])<datetime.datetime.fromisoformat(stop['deadlineUTC'].replace('Z','+00:00'))
assert identity['storageReservationRestored'] and identity['packageDataRetained']
integrity=json.loads((q/'integrity.json').read_text());assert integrity['allAPKAssetsIdenticalTo120']
limits=['Home/Settings-only checks; no full mission or broad gameplay regression, physical phone, Music playback/download, sign-in, purchase or network update installation test.']
verification=dict(version='0.99.121',versionCode=95000221,exactInstalledAPK_SHA256=identity['sha256'],checks=checks,testingStartedUTC='2026-11-28T09:11:21Z',testingStoppedUTC=stop['completedUTC'],deadlineUTC=stop['deadlineUTC'],budgetMinutesMax=20,withinTestBudget=True,fixture='Owned emulator-5562 only; no game-state seeding. Physical taps, UIAutomator and screenshots. Original Music/UI preferences and viewport restored. App stopped.',geometry='All 11 original body boxes match at 7 viewport sizes, with at least48dp footer targets.',integrity=integrity,remainingUnverified=limits,publication=False)
(q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))
'''
(q/'package121.py').write_text(header+tail)
