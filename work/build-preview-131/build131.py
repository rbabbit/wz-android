"""Package the requested local small APK; no runtime, emulator or test tasks."""
from pathlib import Path
import os,subprocess,hashlib,json,shutil,re
R=Path.cwd();Q=R/'work/build-preview-131';out=Path('C:/timerApp/releases/0.99.131-local');out.mkdir(exist_ok=True)
env=os.environ.copy();env.update(JAVA_HOME='C:/Program Files/Android/Android Studio/jbr',ANDROID_HOME='C:/Users/punke/AppData/Local/Android/Sdk')
env['PATH']=env['JAVA_HOME']+'/bin;'+env.get('PATH','')
# This retained original key has the same signing certificate as direct130.
env.update(WZ_RELEASE_KEYSTORE='C:/Users/punke/.android/debug.keystore',WZ_RELEASE_KEY_ALIAS='AndroidDebugKey',WZ_RELEASE_STORE_PASSWORD='android',WZ_RELEASE_KEY_PASSWORD='android')
identity=subprocess.run([env['JAVA_HOME']+'/bin/keytool.exe','-list','-v','-keystore',env['WZ_RELEASE_KEYSTORE'],'-alias',env['WZ_RELEASE_KEY_ALIAS'],'-storepass:env','WZ_RELEASE_STORE_PASSWORD'],env=env,capture_output=True,text=True,check=True)
cert=re.search(r'SHA256:\s*([A-Fa-f0-9:]+)',identity.stdout).group(1).replace(':','').lower()
assert cert=='4499efe00477c7c724c06a1dd96f935864548665c13ab5e2bd0a9c0f83f7cb15','Existing direct signing identity required'
command=[str(R/'gradlew.bat'),':app:assembleRelease','-PplayStoreBuild=false','-PdirectDataDownload=true','-PwarzoneMonetisationTest=true','-PwarzoneMonetisationLive=false','--offline','--no-daemon','--console=plain',
 '-x',':app:lintVitalRelease','-x',':app:lintVitalAnalyzeRelease','-x',':app:lintVitalReportRelease','-Dorg.gradle.jvmargs=-Xmx4g -XX:MaxMetaspaceSize=1g -XX:-HeapDumpOnOutOfMemoryError -Dfile.encoding=UTF-8']
with (Q/'build.log').open('w',encoding='utf-8') as log:result=subprocess.run(command,cwd=R,env=env,stdout=log,stderr=subprocess.STDOUT)
env.pop('WZ_RELEASE_STORE_PASSWORD',None);env.pop('WZ_RELEASE_KEY_PASSWORD',None)
if result.returncode:raise RuntimeError('APK compilation failed; see work/build-preview-131/build.log')
name='Warzone-2100-Android-0.99.131-Simple-Build-Preview-Test.apk';target=out/name;delivery=Path('C:/Users/punke/Downloads')/name
assert not target.exists() and not delivery.exists(),'Previous deliveries must be preserved'
shutil.copy2(R/'app/build/outputs/apk/release/app-release.apk',target)
signature=subprocess.check_output([env['JAVA_HOME']+'/bin/java.exe','-jar',env['ANDROID_HOME']+'/build-tools/36.0.0/lib/apksigner.jar','verify','--print-certs',str(target)],text=True)
actual=re.search(r'Signer #1 certificate SHA-256 digest: ([a-f0-9]+)',signature).group(1);assert actual==cert
with target.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
os.link(target,delivery);delivery.with_suffix('.apk.sha256').write_text(sha+'  '+name+'\n')
record={'version':'0.99.131','versionCode':95000231,'delivery':str(delivery),'retainedAPK':str(target),'bytes':target.stat().st_size,'sha256':sha,'certificateSHA256':cert,'signed':True,'externalData':True,'existing130DataManifestRetained':True,'testsRun':False,'emulatorUsed':False,'runtimeVerified':False,'published':False}
(Q/'DELIVERY.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
