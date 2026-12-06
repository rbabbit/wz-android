"""Read-only source plan by default. --execute is held for root's verified APK.

Reuse the vetted 204 raw-ZIP copier, without extracting/duplicating its 8GB data.
The small overlay includes both reconstructors and verifies every replacement.
No Git index, commit, remote, APK, feed or deployment operation is performed.
"""
from pathlib import Path, PurePosixPath
from hashlib import file_digest, sha256
from zipfile import ZipFile, ZIP_DEFLATED
import argparse, importlib.util, json, re, sys, zlib

WORK=Path(__file__).resolve().parent
ROOT=WORK.parents[1]
PREFIX='work/release-205-production-20261206/'
BASE=Path('C:/timerApp/releases/0.99.204-local/Warzone-2100-Android-0.99.204-Local-FFA-Telemetry-QA-r2-Source.zip')
BASE_BYTES=7997793312
BASE_SHA='7d88f7eea9a1bcf1bc24f7c90c2779f4468614f3ea1240475404bc11eaf9dd52'
MANIFEST='WARZONE-205-SOURCE-DELIVERY.json'
JAVA='app/src/main/java/com/rbabbit/blocknight/warzone/'
APP=('app/build.gradle.kts',JAVA+'MainActivity.java',JAVA+'GameModeTotals.java',
     *(JAVA+'FfaTelemetry'+s+'.java' for s in ['Channel','Protocol','Store','Tracker','Worker']),
     'app/src/main/assets/warzone-html-session.js','app/src/telemetryQa/AndroidManifest.xml',
     'app/src/telemetryQa/res/xml/telemetry_qa_network.xml')
VPS=('wz2100_schema3.py','wz2100_mode_totals.py','wz2100_public_battles.py')
EVIDENCE=('README.md','build.py','verify_java.py','JAVA-VERIFICATION.json','package_source.py')
HELPER=WORK/'RECONSTRUCT-205-HELPER.py'
if not HELPER.exists():HELPER=ROOT/'work/local-ffa-telemetry-204/package.py'
spec=importlib.util.spec_from_file_location('retained_source_copier',HELPER)
helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
old_excluded=helper.excluded

def excluded(name):
    return old_excluded(name) or PurePosixPath(name.lower()).suffix in {'.db','.sqlite','.log'}

helper.excluded=excluded;helper.MANIFEST=MANIFEST

def checksum(path):
    with path.open('rb') as stream:return file_digest(stream,'sha256').hexdigest()

def read_source(path, target):
    if excluded(target) or path.is_symlink() or not path.is_file():raise ValueError('Unsafe or missing source: '+target)
    before=path.stat();data=path.read_bytes();after=path.stat()
    if (before.st_mtime_ns,before.st_size)!=(after.st_mtime_ns,after.st_size):raise ValueError('Source changed during read: '+target)
    if re.search(rb'-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{50,}\b',data):
        raise ValueError('Secret material rejected; value withheld: '+target)
    return data

def source_identity(data, expected, name):
    if sha256(data).hexdigest()!=expected:raise ValueError('Source differs from built snapshot: '+name)

def snapshot(build_path, includes):
    build=json.loads(build_path.read_text())
    if (build.get('version'),build.get('versionCode'),build.get('sha256'),build.get('telemetryQa'),build.get('productionFfa'))!=('0.99.205',95000314,'1bd02e1c6daf2d7d7f9599042a0ba9fa15cda0f133aa04513bd60b77f0b0002a',False,True):
        raise ValueError('Expected exact production205r1 build receipt')
    apk=Path(build['candidate'])
    if apk.stat().st_size!=build['bytes']:raise ValueError('APK size mismatch')
    if BASE.stat().st_size!=BASE_BYTES or BASE.with_suffix('.zip.sha256').read_text().split()[0]!=BASE_SHA:
        raise ValueError('Retained204 base/receipt mismatch')
    entries,blocked=helper.base_inventory(BASE);by_name={i.filename:i for i in entries}
    files={};origins={};app_evidence={}
    def add(target,path):
        data=read_source(path,target)
        if target in files and files[target]!=data:raise ValueError('Conflicting overlay target: '+target)
        files[target]=data;origins[target]=str(path.relative_to(ROOT)).replace('\\','/')
        return data
    java_verification=json.loads((WORK/'JAVA-VERIFICATION.json').read_text())
    channel_key=JAVA+'FfaTelemetryChannel.java'
    channel_hash=java_verification['sourceSha256'].get(channel_key.replace('/','\\')) or java_verification['sourceSha256'].get(channel_key)
    with ZipFile(BASE) as base:
        for name in APP:
            path=ROOT/name;data=add(name,path)
            if path.stat().st_mtime>apk.stat().st_mtime+2:raise ValueError('App source changed after APK build: '+name)
            expected=build['sourceSha256'].get(name)
            if expected:source_identity(data,expected,name);app_evidence[name]='build receipt SHA256'
            elif name==channel_key:
                if (WORK/'JAVA-VERIFICATION.json').stat().st_mtime>apk.stat().st_mtime+2:raise ValueError('Missing pre-build Channel evidence')
                source_identity(data,channel_hash,name);app_evidence[name]='pre-build Java verification SHA256 + source timestamp'
            else:
                if name not in by_name or base.read(name)!=data:raise ValueError('Unbound app source differs from retained204: '+name)
                app_evidence[name]='byte-identical retained204 source'
    # Detect omitted app Java/manifest changes without copying the checkout.
    paths=[ROOT/'app/src/main/AndroidManifest.xml',ROOT/'build.gradle.kts',ROOT/'settings.gradle.kts']
    for directory in ['app/src/main/java','app/src/playRelease/java','app/src/telemetryQa']:
        paths.extend(p for p in (ROOT/directory).rglob('*') if p.is_file())
    for path in paths:
        name=path.relative_to(ROOT).as_posix()
        if name in files or excluded(name):continue
        data=path.read_bytes();old=by_name.get(name)
        if old is None or old.file_size!=len(data) or old.CRC!=zlib.crc32(data):raise ValueError('Omitted app difference versus204: '+name)
    old_apk=Path('C:/timerApp/releases/0.99.204-local/Warzone-2100-Android-0.99.204-Local-FFA-Telemetry-QA-r2.apk')
    with ZipFile(apk) as current,ZipFile(old_apk) as prior:
        assets=lambda z:{i.filename:(i.CRC,i.file_size) for i in z.infolist() if i.filename.startswith('assets/')}
        current_assets,prior_assets=assets(current),assets(prior)
        generated_assets=[name for name in sorted(current_assets.keys()|prior_assets.keys()) if current_assets.get(name)!=prior_assets.get(name)]
        if set(generated_assets)-{'assets/dexopt/baseline.prof','assets/dexopt/baseline.profm'}:
            raise ValueError('Game assets differ from retained204; expand reviewed source scope before packaging')
        if current.read('assets/warzone-html-session.js')!=files['app/src/main/assets/warzone-html-session.js']:raise ValueError('Packaged session JS mismatch')
        asset_count=len(assets(current))
    for leaf in VPS:add('tools/vps/'+leaf,WORK/'server'/leaf)
    # The server folder is source/QA only; runtime stores/raw event files are not selected.
    for path in sorted((WORK/'server').glob('*.py')):add(PREFIX+'server/'+path.name,path)
    for leaf in ['manifest.json','test-receipt.json']:
        if (WORK/'server'/leaf).exists():add(PREFIX+'server/'+leaf,WORK/'server'/leaf)
    for leaf in EVIDENCE:add(PREFIX+leaf,WORK/leaf)
    add(build_path.relative_to(ROOT).as_posix(),build_path)
    for name in includes:
        if not name.startswith(PREFIX) or any(p in {'fallback','host-tests','__pycache__'} for p in PurePosixPath(name).parts):raise ValueError('Additional evidence outside reviewed205 scope')
        if PurePosixPath(name).suffix not in {'.json','.md','.txt','.py','.js','.cjs','.png','.webp'}:raise ValueError('Unsupported evidence type')
        if PurePosixPath(name).suffix not in {'.py','.js','.cjs'} and re.search(r'raw|events|attempts|journal|private',PurePosixPath(name).name,re.I):
            raise ValueError('Private/raw evidence cannot enter public source overlay')
        add(name,ROOT/name)
    # Small source documents/rebuild recipe are generated inside the archive only.
    rebuild='''"""Rebuild205 direct candidate using process-only existing signing inputs."""
from pathlib import Path
import os,subprocess
root=Path(__file__).resolve().parents[1]
required=('WZ_RELEASE_KEYSTORE','WZ_RELEASE_KEY_ALIAS','WZ_RELEASE_STORE_PASSWORD','WZ_RELEASE_KEY_PASSWORD')
if any(not os.environ.get(k) for k in required):raise SystemExit('Set existing WZ_RELEASE_* environment locally; credentials are never source.')
subprocess.run([str(root/('gradlew.bat' if os.name=='nt' else 'gradlew')),':app:assembleRelease','-PwarzoneTelemetryProductionFfa=true','-PwarzoneTelemetryQa=false','-PplayStoreBuild=false','-PdirectDataDownload=true','-PwarzoneMonetisationTest=true','-PwarzoneMonetisationLive=false','--offline','--no-daemon','--console=plain','-x',':app:lintVitalRelease','-x',':app:lintVitalAnalyzeRelease','-x',':app:lintVitalReportRelease'],cwd=root,check=True)
print('Output: app/build/outputs/apk/release/app-release.apk; validate independently before publication.')
'''
    docs={'tools/rebuild-release-205.py':rebuild,'docs/releases/0.99.205-source.md':
          '# Warzone2100 Android0.99.205 candidate source\n\nAPK SHA256 '+build['sha256']+'; code95000314. FreshFFA schema3 HTTPS receipts; restoredFFA and other modes retain schema2. Direct signing certificate4499ef remains unchanged. Existing203 direct test-ad configuration is preserved; no live-ad conversion or Play upload. Server code is a separate deployment. QA204 remains an optional local variant; QA history is never imported into production. Exact runtime verification/approval is recorded separately; source integrity is not gameplay certification.\n'}
    for name,value in docs.items():files[name]=value.encode();origins[name]='generated:'+name
    file_rows={name:{'bytes':len(data),'sha256':sha256(data).hexdigest(),'sourcePath':origins[name]} for name,data in sorted(files.items())}
    snapshot_hash=sha256(json.dumps(file_rows,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    manifest={'schema':1,'version':'0.99.205','versionCode':95000314,'scope':'Production FFA candidate source; publication and runtime verification are separate.',
              'base':{'name':BASE.name,'bytes':BASE_BYTES,'sha256':BASE_SHA,'entries':len(entries),'identityEvidence':'Retained checksum receipt in plan; full SHA256 required on execution/reconstruction.'},
              'apk':{k:build.get(k) for k in ['version','versionCode','bytes','sha256','certificateSHA256','channel','nativeRebuilt','externalGameDataUnchanged']},'apkName':apk.name,
              'files':file_rows,'sourceSnapshotSHA256':snapshot_hash,'appSourceBinding':app_evidence,'apkAssetsMatchRetained204':asset_count-len(generated_assets),
              'buildGeneratedAssetDifferences':generated_assets,
              'excludedBaseEntries':blocked,'excludedNewEvidence':['private events/attempts','SQLite stores','logs','compiled host JAR/classes','signing inputs/credentials','emulator data'],
              'researchSemantics':'Known topic state and baseline difference; grants may be included; never an invented earned percentage.'}
    github={'baseCommit':'f62e54d1680fcbc3a2eaef3968fcb7b104bce6ad','version':'0.99.205','apkSHA256':build['sha256'],'sourceSnapshotSHA256':snapshot_hash,
            'remoteMutationPerformed':False,'gitIndexOrCommitWritten':False,'files':[{'path':name,**row} for name,row in file_rows.items() if name in APP or name.startswith(('tools/vps/','tools/rebuild-release-205','docs/releases/0.99.205')) or name.startswith(PREFIX)],
            'excluded':'All unrelated dirty checkout files; archives/native objects/private runtime data/credentials; no whole-worktree staging.'}
    return build,manifest,files,github

def reconstruct(args):
    with ZipFile(args.overlay) as archive:
        if len(archive.namelist())!=len(set(archive.namelist())):raise ValueError('Duplicate overlay member')
        manifest=json.loads(archive.read(MANIFEST))
        if manifest.get('version')!='0.99.205':raise ValueError('Wrong overlay version')
        files={}
        for name,row in manifest['files'].items():
            if excluded(name):raise ValueError('Unsafe overlay member')
            data=archive.read('source/'+name)
            if len(data)!=row['bytes']:raise ValueError('Overlay length mismatch')
            source_identity(data,row['sha256'],name);files[name]=data
    return helper.copy_complete(Path(args.base),Path(args.output),manifest,files)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan',action='store_true');parser.add_argument('--execute',action='store_true')
    parser.add_argument('--build',type=Path,default=WORK/'BUILD-r1.json');parser.add_argument('--mode',choices=['overlay','full'],default='overlay')
    parser.add_argument('--include',action='append',default=[]);parser.add_argument('--approved-plan',type=Path)
    parser.add_argument('--verified-apk-sha256');parser.add_argument('--reconstruct',action='store_true')
    parser.add_argument('--overlay');parser.add_argument('--base',default=str(BASE));parser.add_argument('--output')
    args=parser.parse_args()
    if args.reconstruct:
        if not(args.execute and args.overlay and args.output):parser.error('Reconstruction requires --execute --overlay --output')
        print(json.dumps(reconstruct(args),indent=2));return
    build,manifest,files,github=snapshot(args.build.resolve(),args.include)
    stem=Path(build['candidate']).stem;output=Path(args.output) if args.output else Path('C:/timerApp/releases/0.99.205-local')/(stem+'-Source'+('-Overlay' if args.mode=='overlay' else '')+'.zip')
    plan={'mode':args.mode,'output':str(output),'baseBytes':BASE_BYTES,'baseSHA256':BASE_SHA,'baseRehashedThisRun':False,'sourceFiles':len(files),'sourceBytes':sum(map(len,files.values())),
          'sourceSnapshotSHA256':manifest['sourceSnapshotSHA256'],'apkSHA256':build['sha256'],'apkSourceGuardsPassed':True,'apkAssetsMatch204':manifest['apkAssetsMatchRetained204'],
          'excludedBaseEntries':len(manifest['excludedBaseEntries']),'completeSource':args.mode=='full','githubSourceManifest':github,'remoteMutationPerformed':False}
    if not args.execute:print(json.dumps(plan,indent=2));return
    if not(args.approved_plan and args.verified_apk_sha256==build['sha256']):parser.error('Root must supply --approved-plan and --verified-apk-sha256 after exact APK integration proof')
    approved=json.loads(args.approved_plan.read_text())
    if approved['sourceSnapshotSHA256']!=plan['sourceSnapshotSHA256'] or approved['apkSHA256']!=build['sha256']:raise ValueError('Source/APK changed since approved plan')
    if checksum(Path(build['candidate']))!=build['sha256']:raise ValueError('APK SHA256 mismatch')
    if args.mode=='full':print(json.dumps(helper.copy_complete(BASE,output,manifest,files),indent=2));return
    if output.exists() or output.with_suffix('.partial').exists():raise ValueError('Preserve existing overlay or partial')
    output.parent.mkdir(parents=True,exist_ok=True);temporary=output.with_suffix('.partial')
    with ZipFile(temporary,'w',ZIP_DEFLATED,compresslevel=6) as archive:
        for name,data in files.items():archive.writestr('source/'+name,data)
        archive.writestr(MANIFEST,json.dumps(manifest,indent=2)+'\n')
        archive.writestr('RECONSTRUCT-205-SOURCE.py',Path(__file__).read_bytes());archive.writestr('RECONSTRUCT-205-HELPER.py',HELPER.read_bytes())
        archive.writestr('GITHUB-205-SOURCE-MANIFEST.json',json.dumps(github,indent=2)+'\n')
        archive.writestr('README-205-SOURCE.txt','This overlay is not standalone complete source. Retain exact204source ZIP named in '+MANIFEST+'.\nExtract both RECONSTRUCT205 Python scripts, then: python -B RECONSTRUCT-205-SOURCE.py --reconstruct --execute --base "<retained204source.zip>" --overlay "<overlay.zip>" --output "<complete205source.zip>"\nThe whole base SHA256 and every replacement SHA256 are checked. Allow about8GB output space. No credentials or network required for reconstruction.\n')
    with ZipFile(temporary) as archive:
        for name,data in files.items():
            if archive.read('source/'+name)!=data:raise ValueError('Overlay readback mismatch')
    result={**plan,'archive':str(output),'bytes':temporary.stat().st_size,'sha256':checksum(temporary),'apkSHA256VerifiedThisRun':True}
    temporary.rename(output);output.with_suffix('.zip.sha256').write_text(result['sha256']+'  '+output.name+'\n');output.with_suffix('.delivery.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError) as error:
        print('205 source package refused: '+str(error),file=sys.stderr);raise SystemExit(1)
