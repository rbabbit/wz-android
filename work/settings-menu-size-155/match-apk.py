from pathlib import Path
import zipfile,json,hashlib
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
build=json.loads((Q/'BUILD-r9.json').read_text());old=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs/Warzone-2100-Android-0.99.154-Structure-Clearance-Test.apk')
expected={'assets/warzone-command-pages.js','assets/warzone/ui/command-wheel.css','assets/warzone/ui/unit-previews.js','assets/warzone/ui/native-battle-controls.js'}
with zipfile.ZipFile(old)as before,zipfile.ZipFile(build['candidate'])as now:
    assets={n for n in now.namelist()if n.startswith('assets/')};assert assets=={n for n in before.namelist()if n.startswith('assets/')}
    changed={n for n in assets if now.getinfo(n).CRC!=before.getinfo(n).CRC or now.getinfo(n).file_size!=before.getinfo(n).file_size}
    generated={'assets/dexopt/baseline.prof','assets/dexopt/baseline.profm'}
    assert changed-generated==expected,changed
    rows=[]
    for n in sorted(expected):
        local=R/'app/src/main'/n;sha=hashlib.sha256(local.read_bytes()).hexdigest();assert hashlib.sha256(now.read(n)).hexdigest()==sha;rows.append({'path':local.relative_to(R).as_posix(),'sha256':sha})
    native=[]
    for n in sorted(assets):
        if n.endswith('.wasm')or n=='assets/direct-game-data.json':
            sha=hashlib.sha256(now.read(n)).hexdigest();assert sha==hashlib.sha256(before.read(n)).hexdigest();native.append({'path':n,'sha256':sha})
    pages=[n for n in assets if n in ['assets/warzone/'+p+'.html'for p in ['index','index-campaign','index-ffa','index-challenge','index-duel','index-survival']]+['assets/multiplayer/engine.html']]
    for n in pages:assert '/warzone/ui/unit-previews.js' in now.read(n).decode(),n
    manifest=json.loads(now.read('assets/direct-game-data.json'));assert len(manifest['files'])==9
record={'apkSHA256':build['sha256'],'changedAssets':rows,'generatedDexProfilesChanged':sorted(changed&generated),'unchangedNativeAndCacheManifest':native,'allOtherGameAssetsUnchanged':True,'gamePagesUsingSharedSizeService':sorted(pages),'cacheFilesUnchanged':len(manifest['files']),'signer':build['certificateSHA256']}
(Q/'APK-SOURCE-MATCH.json').write_text(json.dumps(record,indent=2));print('PASS exact APK/source assets, all native engines and nine cache payloads unchanged; pages',len(pages))
