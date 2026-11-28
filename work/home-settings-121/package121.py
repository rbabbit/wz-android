from pathlib import Path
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
base = Path('C:/timerApp/releases/Warzone-2100-Android-0.99.120-Maze-Escort-Crystal-Fixes-Source.zip')
assert sha(base) == '54e12c7787560be0b7bc9b6689b7031d309e1a60539ea496fd64955504a66feb'
names = set(json.loads((q/'changed-files.json').read_text()))
names.update(['AGENTS.md','README-HOME-SETTINGS-0.99.121.md','docs/qa/HOME-SETTINGS-0.99.121-2026-11-28.md'])
for p in q.rglob('*'):
    if p.is_file() and '__pycache__' not in p.parts and p.suffix in {'.py','.js','.json','.jsonl','.md','.log','.png','.xml','.txt','.zip','.java','.patch','.svg'}:
        names.add(p.relative_to(r).as_posix())
for n in names:
    assert (r/n).is_file(), n
apk = Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.121-Home-Settings-Test.apk')
out = Path('C:/timerApp/releases/Warzone-2100-Android-0.99.121-Home-Settings-Source.zip')
frozen = Path('C:/timerApp/releases/0.99.121-home-settings')
assert not apk.exists() and not out.exists() and not frozen.exists()
frozen.mkdir()
shutil.copyfile(apk_source,apk)
shutil.copyfile(apk_source,frozen/apk.name)
delivery = dict(version='0.99.121',versionCode=95000221,apk=str(apk),apkSHA256=identity['sha256'],source=str(out),normalDemoAds=True,retainedSigningIdentity=True,exactInstalledAPK=True,testingStoppedUTC=stop['completedUTC'],remainingUnverified=limits,publication=False)
manifest = {n:sha(r/n) for n in sorted(names)}
print('Packaging preserved complete source with',len(names),'current overlay files',flush=True)
with zipfile.ZipFile(base) as old, base.open('rb') as raw, zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
    entries = sorted(old.infolist(),key=lambda e:e.header_offset)
    for i,entry in enumerate(entries):
        if entry.filename in names:
            continue
        end = entries[i+1].header_offset if i+1<len(entries) else old.start_dir
        raw.seek(entry.header_offset)
        clone = copy.copy(entry)
        clone.header_offset = new.fp.tell()
        left = end-entry.header_offset
        while left:
            block=raw.read(min(4*1024*1024,left))
            assert block
            new.fp.write(block)
            left-=len(block)
        new.filelist.append(clone)
        new.NameToInfo[clone.filename]=clone
        new.start_dir=new.fp.tell()
        new._didModify=True
    for n in sorted(names):
        new.write(r/n,n)
    new.writestr('HOME-SETTINGS-121-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
    new.writestr('HOME-SETTINGS-121-DELIVERY.json',json.dumps(delivery,indent=2))
with zipfile.ZipFile(out) as z:
    assert len(z.namelist()) == len(set(z.namelist()))
    for n,digest in manifest.items():
        assert hashlib.sha256(z.read(n)).hexdigest() == digest,n
assert sha(apk) == identity['sha256'] == sha(frozen/apk.name)
delivery.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True,overlayFiles=len(names))
(q/'DELIVERY.json').write_text(json.dumps(delivery,indent=2))
(frozen/'DELIVERY.json').write_bytes((q/'DELIVERY.json').read_bytes())
(frozen/'VERIFICATION.json').write_bytes((q/'VERIFICATION.json').read_bytes())
print(json.dumps(delivery,indent=2),flush=True)
