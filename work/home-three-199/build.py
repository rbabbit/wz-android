"""Build a local direct-channel candidate; preserve earlier APKs and native/data files."""
from pathlib import Path
import hashlib,json,os,re,shutil,subprocess,sys
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
revision=sys.argv[1] if len(sys.argv)>1 else 'r1'
out=Path('C:/timerApp/releases/0.99.199-local');out.mkdir(exist_ok=True)
target=out/('Warzone-2100-Android-0.99.199-Three-Per-Row-'+revision+'.apk')
assert not target.exists(), 'Preserve earlier candidates'
env=os.environ.copy();env.update(JAVA_HOME='C:/Program Files/Android/Android Studio/jbr',ANDROID_HOME='C:/Users/punke/AppData/Local/Android/Sdk',
 WZ_RELEASE_KEYSTORE='C:/Users/punke/.android/debug.keystore',WZ_RELEASE_KEY_ALIAS='AndroidDebugKey',WZ_RELEASE_STORE_PASSWORD='android',WZ_RELEASE_KEY_PASSWORD='android')
env['PATH']=env['JAVA_HOME']+'/bin;'+env.get('PATH','')
cmd=[str(R/'gradlew.bat'),':app:assembleRelease','-PplayStoreBuild=false','-PdirectDataDownload=true','-PwarzoneMonetisationTest=true','-PwarzoneMonetisationLive=false','--offline','--no-daemon','--console=plain',
 '-x',':app:lintVitalRelease','-x',':app:lintVitalAnalyzeRelease','-x',':app:lintVitalReportRelease','-Dorg.gradle.jvmargs=-Xmx4g -XX:MaxMetaspaceSize=1g -XX:-HeapDumpOnOutOfMemoryError -Dfile.encoding=UTF-8']
with (Q/('build-'+revision+'.log')).open('w',encoding='utf-8') as log:
 p=subprocess.run(cmd,cwd=R,env=env,stdout=log,stderr=subprocess.STDOUT)
if p.returncode:raise RuntimeError('Compilation failed; inspect build log')
shutil.copy2(R/'app/build/outputs/apk/release/app-release.apk',target)
certs=subprocess.check_output([env['JAVA_HOME']+'/bin/java.exe','-jar',env['ANDROID_HOME']+'/build-tools/36.0.0/lib/apksigner.jar','verify','--print-certs',str(target)],text=True)
cert=re.search(r'Signer #1 certificate SHA-256 digest: ([a-f0-9]+)',certs).group(1)
assert cert=='4499efe00477c7c724c06a1dd96f935864548665c13ab5e2bd0a9c0f83f7cb15'
with target.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
record={'version':'0.99.199','versionCode':95000308,'candidate':str(target),'bytes':target.stat().st_size,'sha256':sha,
 'certificateSHA256':cert,'nativeRebuilt':False,'externalGameDataUnchanged':True,'published':False,'verification':'pending'}
(Q/('BUILD-'+revision+'.json')).write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record),flush=True)
















