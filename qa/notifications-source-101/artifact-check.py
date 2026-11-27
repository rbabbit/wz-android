from pathlib import Path
import zipfile,hashlib,json,subprocess,shutil,datetime
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
P=Path('C:/timerApp/releases/0.99.101-notification-source-audit');P.mkdir(exist_ok=True)
apk=P/'Warzone-2100-Android-0.99.101-Notifications-Test.apk';assert not apk.exists();shutil.copyfile(R/'app/build/outputs/apk/release/app-release.apk',apk)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
names=['warzone-towers-notices.js','warzone/ui/battle-notifications.css']
for parent in ['warzone','multiplayer']:
 names += [x.relative_to(R/'app/src/main/assets').as_posix() for x in (R/'app/src/main/assets'/parent).glob('warzone2100*') if x.suffix in ['.js','.wasm']]
with zipfile.ZipFile(apk) as z:
 for n in names:assert z.read('assets/'+n)==(R/'app/src/main/assets'/n).read_bytes(),n
 for n in ['warzone/warzone2100.data','multiplayer/warzone2100.data']:
  assert hashlib.sha256(z.read('assets/'+n)).hexdigest()==sha(R/'warzone-data/src/main/assets'/n),n
build=json.loads((R/'vendor/native-099/native-build.json').read_text());integrated=json.loads((R/'vendor/native-099/runtime-integration.json').read_text());assert build['passed'] and build['noGameplayObjectsChanged'] and build['warmSourcesObjectsLibrariesAndRawOutputsUnchanged'] and integrated['passed'] and integrated['dataUnchanged'] and integrated['noWASMBinaryPatching']
sig=subprocess.run(['C:/Program Files/Android/Android Studio/jbr/bin/java.exe','-jar','C:/Users/punke/AppData/Local/Android/Sdk/build-tools/37.0.0/lib/apksigner.jar','verify','--verbose',str(apk)],capture_output=True,text=True);assert sig.returncode==0,sig.stdout+sig.stderr
result={'apk':str(apk),'sha256':sha(apk),'bytes':apk.stat().st_size,'signatureVerified':True,'sourcePayloadMatches':True,'nativeIntegrationPassed':True,'frozenDataUnchanged':True,'installedOrEmulatorTested':False,'payloadsCompared':names,'verificationStoppedUtc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(Q/'artifact.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='payloadsCompared'},indent=2))
