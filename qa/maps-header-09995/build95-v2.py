"""Build both distribution channels. Supply signing secrets only through environment."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess
ROOT=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
OUT=Path('C:/timerApp/releases/0.99.95-maps-test');OUT.mkdir(exist_ok=True)
env=os.environ.copy();env['JAVA_HOME']='C:/Program Files/Android/Android Studio/jbr';env['ANDROID_HOME']='C:/Users/punke/AppData/Local/Android/Sdk'
env['PATH']=env['JAVA_HOME']+'/bin;'+env['PATH']
base=[str(ROOT/'gradlew.bat'),'--offline','--no-daemon','--console=plain','-Dorg.gradle.jvmargs=-Xmx4g -XX:MaxMetaspaceSize=1g -XX:-HeapDumpOnOutOfMemoryError -Dfile.encoding=UTF-8']
records=[]
for channel in ['Web']:
 e=env.copy();play=channel=='GooglePlay'
 e['WZ_RELEASE_KEYSTORE']='C:/krishna_App/KrishnaLibrary-Signing/Krishna-Library-Release.jks' if play else 'C:/Users/punke/.android/debug.keystore'
 e['WZ_RELEASE_KEY_ALIAS']='key0' if play else 'androiddebugkey'
 e['WZ_RELEASE_STORE_PASSWORD']=env['WZ_SIGNING_PASSWORD'] if play else 'android'
 e['WZ_RELEASE_KEY_PASSWORD']=e['WZ_RELEASE_STORE_PASSWORD']
 args=[':app:assembleRelease']+([':app:bundleRelease'] if play else [])+['-PplayStoreBuild='+str(play).lower()]
 if play:args+=['-PwarzoneAdMobAppId=ca-app-pub-3430279660625393~3119801475','-PwarzoneAdMobRewardedUnit=ca-app-pub-3430279660625393/5338770704']
 with (Q/(channel.lower()+'-build.log')).open('w') as log:
  p=subprocess.run(base+args,cwd=ROOT,env=e,stdout=log,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError(channel+' build failed; see channel log')
 for suffix,src in [('apk',ROOT/'app/build/outputs/apk/release/app-release.apk')]+([('aab',ROOT/'app/build/outputs/bundle/release/app-release.aab')] if play else []):
  dest=OUT/('Warzone-2100-Android-0.99.95-'+channel+'-2.'+suffix)
  assert not dest.exists(),'Preserve previous output'
  shutil.copy2(src,dest)
  with dest.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
  records.append({'channel':channel,'path':str(dest),'bytes':dest.stat().st_size,'sha256':h})
  print(dest.name,dest.stat().st_size,h,flush=True)
(Q/'artifacts.json').write_text(json.dumps(records,indent=2))
