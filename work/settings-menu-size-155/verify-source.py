from pathlib import Path
import zipfile,json,hashlib
Q=Path(__file__).resolve().parent;O=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs')
source=O/'Warzone-2100-Android-0.99.155-Settings-Menu-Size-Test-Source.zip';apk=O/'Warzone-2100-Android-0.99.155-Settings-Menu-Size-Test.apk'
with zipfile.ZipFile(source)as z:
    manifest=json.loads(z.read('SETTINGS-MENU-SIZE-155-SOURCE-MANIFEST.json'))
    for name,sha in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha,name
    for row in json.loads((Q/'APK-SOURCE-MATCH.json').read_text())['changedAssets']:
        assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256'],row['path']
    for name in ['HomeSettingsDialog','MenuItemSettings','GameLanguage','BattleControls']:
        path='app/src/main/java/com/rbabbit/blocknight/warzone/'+name+'.java'
        assert path in manifest and hashlib.sha256(z.read(path)).hexdigest()==hashlib.sha256((Q.parents[1]/path).read_bytes()).hexdigest(),path
    # The direct APK merges the app and warzone-data asset roots.
    for row in json.loads((Q/'APK-SOURCE-MATCH.json').read_text())['unchangedNativeAndCacheManifest']:
        if row['path'].endswith('.wasm'):
            candidates=[root+row['path']for root in ['app/src/main/','warzone-data/src/main/']]
            assert any(n in z.namelist()and hashlib.sha256(z.read(n)).hexdigest()==row['sha256']for n in candidates),row['path']
    assert not any(n.lower().endswith(('.keystore','.jks'))for n in z.namelist())
    print('Overlay/source assets match; checking all complete-archive CRCs',flush=True)
    assert z.testzip()is None;entries=len(z.namelist())
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
a=sha(apk);assert a==json.loads((Q/'BUILD-r9.json').read_text())['sha256'];s=sha(source)
(O/'CHECKSUMS-0.99.155.txt').write_text(a+'  '+apk.name+'\n'+s+'  '+source.name+'\n')
record={'entries':entries,'bytes':source.stat().st_size,'sha256':s,'overlaidFilesVerified':len(manifest),'allArchiveCRCsVerified':True,'canonicalNativeEnginesAndApkAliasesVerified':True,'signingKeysExcluded':True,'apkSHA256':a}
(Q/'SOURCE-VERIFIED.json').write_text(json.dumps(record,indent=2));(O/'Settings-Menu-Size-0.99.155-Source-Verified.json').write_text(json.dumps(record,indent=2));print('PASS complete matching source',entries,'entries',s,flush=True)
