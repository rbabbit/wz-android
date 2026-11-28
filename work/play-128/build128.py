"""Make the requested local signed Google Play AAB, retaining install-time PAD."""
from pathlib import Path
import getpass,hashlib,json,os,shutil,subprocess,sys
ROOT=Path.cwd();Q=ROOT/'work/play-128';OUT=Path('C:/timerApp/releases/0.99.128-GooglePlay')
OUT.mkdir(parents=True,exist_ok=True)
target=OUT/'Warzone-2100-Android-0.99.128-GooglePlay.aab'
assert not target.exists(),'Existing bundle preserved; choose a new output before rebuilding.'
env=os.environ.copy()
env['JAVA_HOME']='C:/Program Files/Android/Android Studio/jbr'
env['ANDROID_HOME']='C:/Users/punke/AppData/Local/Android/Sdk'
env['PATH']=env['JAVA_HOME']+'/bin;'+env['PATH']
env['WZ_RELEASE_KEYSTORE']='C:/krishna_App/KrishnaLibrary-Signing/Krishna-Library-Release.jks'
env['WZ_RELEASE_KEY_ALIAS']='key0'
password=env.get('WZ_SIGNING_PASSWORD') or getpass.getpass('Signing password: ')
env['WZ_RELEASE_STORE_PASSWORD']=password;env['WZ_RELEASE_KEY_PASSWORD']=password
command=[sys.executable,str(ROOT/'tools/build-play-release.py'),'--admob-app-id','ca-app-pub-3430279660625393~3119801475','--admob-rewarded-unit','ca-app-pub-3430279660625393/5338770704']
print('Building signed 0.99.128 Google Play bundle with install-time warzone_data.',flush=True)
with (Q/'build.log').open('w',encoding='utf-8') as log:
    result=subprocess.run(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
env.pop('WZ_RELEASE_STORE_PASSWORD',None);env.pop('WZ_RELEASE_KEY_PASSWORD',None);password=None
if result.returncode:raise RuntimeError('Play build failed; see work/play-128/build.log')
shutil.copy2(ROOT/'app/build/outputs/bundle/release/app-release.aab',target)
with target.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
record=dict(versionName='0.99.128',versionCode=95000228,applicationId='com.rbabbit.warzonetowers.lab',AAB=str(target),bytes=target.stat().st_size,sha256=sha,PlayAssetDelivery='warzone_data / install-time',liveAds=True,uploadToGooglePlay=False,publishedAPKUnchanged=True)
delivery=Path.home()/'Downloads'/target.name
assert not delivery.exists();os.link(target,delivery)
record['deliveryAAB']=str(delivery)
(Q/'BUILD.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2),flush=True)
