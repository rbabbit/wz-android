"""Freeze the exact locally tested APK and overlay the retained complete source."""
from pathlib import Path
import copy, hashlib, json, shutil, zipfile

r = Path(__file__).resolve().parents[2]
q = Path(__file__).resolve().parent
def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

identity = json.loads((q/'installed-identity.json').read_text())
apk_source = q/'final120.apk'
assert sha(apk_source) == identity['sha256']
assert identity['storageReservationRestored'] and identity['packageDataRetained']
checks = [json.loads(line) for line in (q/'checks.jsonl').read_text().splitlines() if line.strip()]
assert len(checks) == 23 and all(c['passed'] for c in checks)
stop = json.loads((q/'test-completed.json').read_text())
assert stop['focusedChecksStopped'] and stop['viewOnlyFixtureRemoved']

old_apk = Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.119-Rewards-Art-Footer-Feedback-Test.apk')
assert sha(old_apk) == 'e8ff5e46bb80fdf1b0137f2d3250826c05a6f56b9b47c9c0d7cadcb025f0c6b5'
with zipfile.ZipFile(old_apk) as a, zipfile.ZipFile(apk_source) as b:
    aa = {x.filename:(x.CRC,x.file_size) for x in a.infolist() if x.filename.startswith('assets/') and not x.filename.startswith('assets/dexopt/')}
    bb = {x.filename:(x.CRC,x.file_size) for x in b.infolist() if x.filename.startswith('assets/') and not x.filename.startswith('assets/dexopt/')}
    changed = sorted(n for n in aa.keys() & bb.keys() if aa[n] != bb[n])
    added = sorted(bb.keys()-aa.keys())
    assert changed == ['assets/warzone/crystal-skirmish-map.js','assets/warzone/ui/command-wheel.css','assets/warzone/ui/command-wheel.js','assets/warzone/world-build.js']
    assert added == ['assets/warzone/ui/icons/lock.svg'] and not aa.keys()-bb.keys()
    for n in changed+added:
        assert b.read(n) == (r/'app/src/main'/n).read_bytes(), n
integrity = dict(apkSHA256=identity['sha256'], comparedWithVersion='0.99.119', changedAssets=changed, addedAssets=added, packagedBytesMatchSource=True, allOtherNativeAndMediaAssetsUnchanged=True)
(q/'integrity.json').write_text(json.dumps(integrity, indent=2))

rows = json.loads((r/'map/ffa-crystal-skirmish/struct.json').read_text())['structures']
gates = [x for x in rows if x.get('player') == 'scavenger']
assert len(rows) == 83 and len(gates) == 23 and all(x['name'] == 'A0HardcreteMk1Gate' for x in gates)
assert not any(x.get('id') == 314 for x in rows)
assert all(('startpos' in x and isinstance(x['startpos'],int)) or x.get('player') == 'scavenger' for x in rows)
old_check = q/'map-source-checks.json'
if old_check.exists() and not (q/'candidate-ownership-only-map-source-checks.json').exists():
    old_check.rename(q/'candidate-ownership-only-map-source-checks.json')
old_check.write_text(json.dumps(dict(totalStructures=83, retainedValidNeutralGates=23, omittedPreviouslyRejectedGateID=314, ownerRepresentationValid=True, originalArchiveRetained=True, edgeAudit='edge-gate-audit.json'),indent=2))

limits = ['Real native progression checked through the first ambush/T2 only. T3/T4 selection and exhausted-stock presentation used a temporary UI-snapshot fixture; native progression, currency and research were not altered. The fixture was removed before return and the app was stopped.', 'No complete Maze mission, later-wave gameplay, broad other-mode regression, physical-phone check, production, purchases, ad-network or new save-persistence test.']
verification = dict(version='0.99.120',versionCode=95000220,exactInstalledAPK_SHA256=identity['sha256'],checks=checks,testingStoppedUTC=stop['completedUTC'],screensReviewed=['FINAL-maze-picker-wide.png','FINAL-maze-picker-phone.png','final-crystal-no-map-error.png'],fixture='Owned headless emulator-5562 only, retained app data. Native Maze mission1 and bundled Crystal map. External UI observer and physical taps/swipe. Temporary view-only T3/T4/zero-stock fixture disclosed below.',viewport=dict(widePhysical='2400x1080',wideWebView='1284x578',phonePhysical='1280x720',phoneWebView='1063x598',restored='2400x1080'),storageReservationRestored=True,remainingUnverified=limits,integrity=integrity,publication=False)
(q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))

base = Path('C:/timerApp/releases/Warzone-2100-Android-0.99.119-Rewards-Art-Footer-Feedback-Source.zip')
assert sha(base) == '5ccdd4a50bd74b12cb22cb61fcb0f045fc865589bb6eaf9b704662bd65b92d8f'
names = set(json.loads((q/'changed-files.json').read_text()))
names.update(['AGENTS.md','README-MAZE-CRYSTAL-FIXES-0.99.120.md','docs/qa/MAZE-CRYSTAL-FIXES-0.99.120-2026-11-28.md'])
for p in q.rglob('*'):
    if p.is_file() and '__pycache__' not in p.parts and p.suffix in {'.py','.js','.json','.jsonl','.md','.log','.png','.xml','.txt','.zip','.java','.patch','.svg'}:
        names.add(p.relative_to(r).as_posix())
for n in names:
    assert (r/n).is_file(), n
apk = Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.120-Maze-Escort-Crystal-Fixes-Test.apk')
out = Path('C:/timerApp/releases/Warzone-2100-Android-0.99.120-Maze-Escort-Crystal-Fixes-Source.zip')
frozen = Path('C:/timerApp/releases/0.99.120-maze-escort-crystal-fixes')
assert not apk.exists() and not out.exists() and not frozen.exists()
frozen.mkdir()
shutil.copyfile(apk_source,apk)
shutil.copyfile(apk_source,frozen/apk.name)
delivery = dict(version='0.99.120',versionCode=95000220,apk=str(apk),apkSHA256=identity['sha256'],source=str(out),normalDemoAds=True,retainedSigningIdentity=True,exactInstalledAPK=True,testingStoppedUTC=stop['completedUTC'],remainingUnverified=limits,publication=False)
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
    new.writestr('MAZE-CRYSTAL-120-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
    new.writestr('MAZE-CRYSTAL-120-DELIVERY.json',json.dumps(delivery,indent=2))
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
