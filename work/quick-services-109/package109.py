"""Preserve the complete 0.99.104 source and overlay the shared wheel repairs."""
from pathlib import Path
import copy, hashlib, json, shutil, zipfile

R = Path(__file__).resolve().parents[2]
Q = Path(__file__).resolve().parent
BASE = Path('C:/timerApp/releases/Warzone-2100-Android-0.99.108-Quick-Menu-Source.zip')
OUT = Path('C:/timerApp/releases/Warzone-2100-Android-0.99.109-Quick-Services-Source.zip')
APK = Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.109-Quick-Services-Test.apk')
FROZEN = Path('C:/timerApp/releases/0.99.109-quick-services/Warzone-2100-Android-0.99.109-Quick-Services-Test.apk')

def sha(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    assert not OUT.exists() and not APK.exists() and not FROZEN.exists(), 'Preserve earlier deliveries'
    assert 'BUILD SUCCESSFUL' in (Q/'build.log').read_text()
    source_apk = R/'app/build/outputs/apk/release/app-release.apk'
    names = set(json.loads((Q/'changed-files.json').read_text()))
    names.add('README-QUICK-SERVICES-0.99.109.md')
    names.update((Q/n).relative_to(R).as_posix() for n in
                 ['SCOPE.md','changed-files.json','before-edit-source.zip','build109.py','build.log','package109.py','budget.json','live109.py','footer-saved-games.png','footer-saved-games.xml','empty-quick-saves.png','empty-quick-saves.xml'])
    scripts = ['warzone/ui/command-wheel.css','warzone/quick-towers.js']
    with zipfile.ZipFile(source_apk) as z:
        for name in scripts:
            assert z.read('assets/'+name) == (R/'app/src/main/assets'/name).read_bytes(), name
    # Rules and native assets are copied unchanged from the preceding APK.
    previous_apk = Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.108-Quick-Menu-Test.apk')
    with zipfile.ZipFile(source_apk) as current, zipfile.ZipFile(previous_apk) as previous:
        before = {i.filename:i for i in previous.infolist()}
        asset_changes = {i.filename for i in current.infolist() if i.filename.startswith('assets/')
                         and (i.filename not in before or (i.CRC,i.file_size) != (before[i.filename].CRC,before[i.filename].file_size))}
        generated_changes = {name for name in asset_changes if name.startswith('assets/dexopt/')}
        assert asset_changes - generated_changes == {'assets/'+p for p in scripts}, sorted(asset_changes)
        assert not {n for n in before if n.startswith('assets/')} - set(current.namelist())
    FROZEN.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source_apk,FROZEN)
    shutil.copyfile(FROZEN,APK)
    apk_hash = sha(FROZEN)
    assert sha(APK) == apk_hash
    for name in names:
        assert (R/name).is_file(), name
        assert (R/name).suffix.lower() not in {'.apk','.jks','.keystore','.pem','.key','.p12'}, name
    manifest = {name:sha(R/name) for name in sorted(names)}
    delivery = {'version':'0.99.109','apk':str(APK),'apkSHA256':apk_hash,'source':str(OUT),
                'syntaxChecked':True,'compilationSucceeded':True,'retainedSigningIdentity':True,
                'testsRun':True,'runtimeStatus':'blocked-fixture-webview','installedExactApk':True,'lintRun':False,'emulatorUsed':True,'runtimeVerified':False,
                'changedApkAssets':sorted(asset_changes),'generatedProfileChanges':sorted(generated_changes),'publication':False,
                'reason':'Exact APK installed on temporary owned5562 fixture. Footer/list observed. Native gameplay blocked by old fixture WebView; follow verification record for further checks.'}
    with zipfile.ZipFile(BASE) as old, BASE.open('rb') as raw, zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
        entries = sorted(old.infolist(),key=lambda e:e.header_offset)
        for index, entry in enumerate(entries):
            if entry.filename in names: continue
            end = entries[index+1].header_offset if index+1 < len(entries) else old.start_dir
            raw.seek(entry.header_offset)
            clone = copy.copy(entry)
            clone.header_offset = new.fp.tell()
            remaining = end - entry.header_offset
            while remaining:
                block = raw.read(min(4*1024*1024,remaining)); assert block
                new.fp.write(block); remaining -= len(block)
            new.filelist.append(clone); new.NameToInfo[clone.filename] = clone
            new.start_dir = new.fp.tell(); new._didModify = True
        for name in sorted(names): new.write(R/name,name)
        new.writestr('QUICK-SERVICES-099109-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
        new.writestr('QUICK-SERVICES-099109-DELIVERY.json',json.dumps(delivery,indent=2))
    with zipfile.ZipFile(OUT) as z:
        assert len(z.infolist()) == len(set(z.namelist()))
        for name, digest in manifest.items(): assert hashlib.sha256(z.read(name)).hexdigest() == digest, name
    delivery.update(sourceSHA256=sha(OUT),sourceBytes=OUT.stat().st_size,apkBytes=APK.stat().st_size,
                    completeSourcePreserved=True,sourceOverlayFiles=len(names))
    (Q/'DELIVERY.json').write_text(json.dumps(delivery,indent=2))
    (FROZEN.parent/'DELIVERY.json').write_text(json.dumps(delivery,indent=2))
    print(json.dumps(delivery,indent=2),flush=True)

if __name__ == '__main__': main()
