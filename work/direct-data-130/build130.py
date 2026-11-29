"""Build requested local artifacts. Secret comes from a private stdin pipe, never source/arguments."""
from pathlib import Path
import os,sys,subprocess,shutil,hashlib,json,re,zipfile
R=Path.cwd();Q=R/'work/direct-data-130';mode=sys.argv[1];assert mode in {'small','play'}
existing='--existing' in sys.argv
password='' if existing else sys.stdin.readline().rstrip('\r\n');assert existing or password,'Signing password required on private stdin'
env=os.environ.copy();env.update(JAVA_HOME='C:/Program Files/Android/Android Studio/jbr',ANDROID_HOME='C:/Users/punke/AppData/Local/Android/Sdk')
env['PATH']=env['JAVA_HOME']+'/bin;'+env.get('PATH','')
env.update(WZ_RELEASE_STORE_PASSWORD=password,WZ_RELEASE_KEY_PASSWORD=password)
if mode=='play':
 env.update(WZ_RELEASE_KEYSTORE='C:/krishna_App/KrishnaLibrary-Signing/Krishna-Library-Release.jks',WZ_RELEASE_KEY_ALIAS='key0')
 command=[sys.executable,str(R/'tools/build-play-release.py'),'--admob-app-id','ca-app-pub-3430279660625393~3119801475','--admob-rewarded-unit','ca-app-pub-3430279660625393/5338770704']
 name='Warzone-2100-Android-0.99.130-GooglePlay.aab';source=R/'app/build/outputs/bundle/release/app-release.aab'
else:
 env.update(WZ_RELEASE_KEYSTORE='C:/Users/punke/.android/Warzone-Direct-Release-130.jks',WZ_RELEASE_KEY_ALIAS='warzone-direct')
 command=[str(R/'gradlew.bat'),':app:assembleRelease','-PplayStoreBuild=false','-PdirectDataDownload=true','-PwarzoneMonetisationTest=true','-PwarzoneMonetisationLive=false','--offline','--no-daemon','--console=plain',
  '-x',':app:lintVitalRelease','-x',':app:lintVitalAnalyzeRelease','-x',':app:lintVitalReportRelease','-Dorg.gradle.jvmargs=-Xmx4g -XX:MaxMetaspaceSize=1g -XX:-HeapDumpOnOutOfMemoryError -Dfile.encoding=UTF-8']
 name='Warzone-2100-Android-0.99.130-Small.apk';source=R/'app/build/outputs/apk/release/app-release.apk'
if not existing:
 with (Q/(mode+'-build.log')).open('w',encoding='utf-8') as log:result=subprocess.run(command,cwd=R,env=env,stdout=log,stderr=subprocess.STDOUT)
env.pop('WZ_RELEASE_STORE_PASSWORD',None);env.pop('WZ_RELEASE_KEY_PASSWORD',None);password=None
if not existing and result.returncode:raise RuntimeError(mode+' build failed; see '+mode+'-build.log')
out=Path('C:/timerApp/releases/0.99.130-local');out.mkdir(exist_ok=True);target=out/name
if not existing:
 assert not target.exists(),'Existing delivery preserved; choose a new build name'
 shutil.copy2(source,target)
else:assert target.is_file()
with target.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
if mode=='small':
 cert=subprocess.check_output([env['JAVA_HOME']+'/bin/java.exe','-jar',env['ANDROID_HOME']+'/build-tools/36.0.0/lib/apksigner.jar','verify','--print-certs',str(target)],text=True)
 expected='4499efe00477c7c724c06a1dd96f935864548665c13ab5e2bd0a9c0f83f7cb15';actual=re.search(r'Signer #1 certificate SHA-256 digest: ([a-f0-9]+)',cert).group(1);assert actual==expected
 with zipfile.ZipFile(target) as z:
  assert not any(n.startswith('assets/') and n.endswith('.data') for n in z.namelist())
  assert 'assets/direct-game-data.json' in z.namelist()
 assert target.stat().st_size<310_000_000
else:
 cert=subprocess.run([env['JAVA_HOME']+'/bin/jarsigner.exe','-verify',str(target)],capture_output=True,text=True,check=True).stdout
 assert 'jar verified' in cert.lower()
 expected='d169ef74377cf79554407b0d538473d0760326c0c6b39428a4b6672e741a44de'
 info=subprocess.check_output([env['JAVA_HOME']+'/bin/keytool.exe','-printcert','-jarfile',str(target)],text=True);actual=re.search(r'SHA256:\s*([A-Fa-f0-9:]+)',info).group(1).replace(':','').lower();assert actual==expected
 with zipfile.ZipFile(target) as z:
  assert 'base/assets/direct-game-data.json' not in z.namelist()
  assert len([n for n in z.namelist() if n.endswith('.data')])==9
  assert 'warzone_data/assets/multiplayer/warzone2100.data' in z.namelist()
  assert 'base/assets/warzone/music/music.data' in z.namelist()
 assert target.stat().st_size>600_000_000
delivery=Path('C:/Users/punke/Downloads')/name;assert not delivery.exists();os.link(target,delivery)
record={'version':'0.99.130','versionCode':95000230,'mode':mode,'file':str(target),'delivery':str(delivery),'bytes':target.stat().st_size,'sha256':sha,'certificateSHA256':actual,'signed':True,'published':False,'externalGameData':mode=='small','installTimePAD':mode=='play'}
(Q/(mode+'-BUILD.json')).write_text(json.dumps(record,indent=2));delivery.with_suffix(delivery.suffix+'.sha256').write_text(sha+'  '+delivery.name+'\n');print(json.dumps(record),flush=True)
