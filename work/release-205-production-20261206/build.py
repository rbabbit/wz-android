"""Build the production FFA telemetry candidate; no upload/feed changes.

The existing direct signing password is read without echo from the terminal.
Private inputs stay in process environment and are never written to receipts.
"""
from pathlib import Path
from hashlib import file_digest,sha256
import getpass,json,os,re,shutil,subprocess,sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
VERSION='0.99.205'
CODE=95000314
CERT='4499efe00477c7c724c06a1dd96f935864548665c13ab5e2bd0a9c0f83f7cb15'

def main():
    revision=sys.argv[1] if len(sys.argv)>1 else 'r1'
    if not re.fullmatch(r'r[1-9][0-9]*',revision):raise ValueError('Invalid revision')
    out=Path('C:/timerApp/releases/0.99.205-local');out.mkdir(exist_ok=True)
    target=out/f'Warzone-2100-Android-{VERSION}-Production-FFA-{revision}.apk'
    if target.exists():raise ValueError('Preserve existing candidate')
    env=os.environ.copy()
    env.update(JAVA_HOME='C:/Program Files/Android/Android Studio/jbr',ANDROID_HOME='C:/Users/punke/AppData/Local/Android/Sdk',
      WZ_RELEASE_KEYSTORE='C:/Users/punke/.android/Warzone-Direct-Release-130.jks',WZ_RELEASE_KEY_ALIAS='warzone-direct')
    secret=env.get('WZ_RELEASE_STORE_PASSWORD') or getpass.getpass('Existing direct signing password: ')
    env['WZ_RELEASE_STORE_PASSWORD']=secret
    env['WZ_RELEASE_KEY_PASSWORD']=env.get('WZ_RELEASE_KEY_PASSWORD') or secret
    env['PATH']=env['JAVA_HOME']+'/bin;'+env.get('PATH','')
    java=env['JAVA_HOME']+'/bin/java.exe'
    keytool=env['JAVA_HOME']+'/bin/keytool.exe'
    inspected=subprocess.run([keytool,'-list','-v','-keystore',env['WZ_RELEASE_KEYSTORE'],'-alias',env['WZ_RELEASE_KEY_ALIAS'],
      '-storepass:env','WZ_RELEASE_STORE_PASSWORD'],env=env,capture_output=True,text=True)
    if inspected.returncode:raise RuntimeError('Direct signing key could not be verified; private details withheld')
    found=re.search(r'SHA256:\s*([A-Fa-f0-9:]+)',inspected.stdout)
    if not found or found[1].replace(':','').lower()!=CERT:raise RuntimeError('Direct signer does not match installed/public APK')
    cmd=[str(ROOT/'gradlew.bat'),':app:assembleRelease','-PwarzoneTelemetryProductionFfa=true','-PwarzoneTelemetryQa=false',
      '-PplayStoreBuild=false','-PdirectDataDownload=true','-PwarzoneMonetisationTest=true','-PwarzoneMonetisationLive=false',
      '--offline','--no-daemon','--console=plain','-x',':app:lintVitalRelease','-x',':app:lintVitalAnalyzeRelease',
      '-x',':app:lintVitalReportRelease','-Dorg.gradle.jvmargs=-Xmx4g -XX:MaxMetaspaceSize=1g -XX:-HeapDumpOnOutOfMemoryError -Dfile.encoding=UTF-8']
    with (HERE/f'build-{revision}.log').open('w',encoding='utf-8') as log:
        result=subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
    if result.returncode:raise RuntimeError('Build failed; inspect local build log')
    shutil.copy2(ROOT/'app/build/outputs/apk/release/app-release.apk',target)
    verified=subprocess.check_output([java,'-jar',env['ANDROID_HOME']+'/build-tools/36.0.0/lib/apksigner.jar','verify','--print-certs',str(target)],text=True)
    cert=re.search(r'Signer #1 certificate SHA-256 digest: ([a-f0-9]+)',verified)[1]
    if cert!=CERT:raise RuntimeError('Candidate signer mismatch')
    baseline=Path('C:/timerApp/releases/0.99.204-local/Warzone-2100-Android-0.99.204-Local-FFA-Telemetry-QA-r2.apk')
    with ZipFile(target) as current,ZipFile(baseline) as old:
        native=lambda z:{i.filename:i.CRC for i in z.infolist() if i.filename.endswith(('.wasm','.data'))}
        if native(current)!=native(old):raise RuntimeError('Unexpected native/data change')
        if current.read('assets/warzone-html-session.js')!=(ROOT/'app/src/main/assets/warzone-html-session.js').read_bytes():
            raise RuntimeError('Packaged FFA script mismatch')
    sources=['app/build.gradle.kts','app/src/main/assets/warzone-html-session.js']
    sources+=['app/src/main/java/com/rbabbit/blocknight/warzone/'+name+'.java' for name in
      ['GameModeTotals','FfaTelemetryTracker','FfaTelemetryStore','FfaTelemetryWorker','FfaTelemetryProtocol']]
    with target.open('rb') as stream:digest=file_digest(stream,'sha256').hexdigest()
    record=dict(version=VERSION,versionCode=CODE,candidate=str(target),bytes=target.stat().st_size,sha256=digest,
      certificateSHA256=cert,channel='direct-production-ffa',telemetryQa=False,productionFfa=True,
      nativeRebuilt=False,externalGameDataUnchanged=True,published=False,verification='pending exact APK integration',
      sourceSha256={name:sha256((ROOT/name).read_bytes()).hexdigest() for name in sources})
    (HERE/f'BUILD-{revision}.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record),flush=True)

if __name__=='__main__':main()
