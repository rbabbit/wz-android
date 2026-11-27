from pathlib import Path
import hashlib,json,zipfile,subprocess
r=Path.cwd();q=r/'qa/notifications-live-100';j=json.loads((q/'installed-8.json').read_text());p=Path(j['apk']);h=lambda b:hashlib.sha256(b).hexdigest()
assert h(p.read_bytes())==j['sha256']
names=['warzone-towers-notices.js','warzone/ui/battle-notifications.css']
for parent in ['warzone','multiplayer']:
 names += [x.relative_to(r/'app/src/main/assets').as_posix() for x in (r/'app/src/main/assets'/parent).glob('warzone2100*') if x.suffix in ['.js','.wasm']]
with zipfile.ZipFile(p) as z:
 for n in names:assert z.read('assets/'+n)==(r/'app/src/main/assets'/n).read_bytes(),n
 for n in ['warzone/warzone2100.data','multiplayer/warzone2100.data']:assert h(z.read('assets/'+n))==h((r/'warzone-data/src/main/assets'/n).read_bytes()),n
build=json.loads((r/'vendor/native-099/native-build.json').read_text());integrated=json.loads((r/'vendor/native-099/runtime-integration.json').read_text());assert build['passed'] and build['warmSourcesObjectsLibrariesAndRawOutputsUnchanged'] and integrated['passed'] and integrated['dataUnchanged'] and integrated['noWASMBinaryPatching']
a=subprocess.run(['C:/Program Files/Android/Android Studio/jbr/bin/java.exe','-jar','C:/Users/punke/AppData/Local/Android/Sdk/build-tools/37.0.0/lib/apksigner.jar','verify','--verbose',str(p)],capture_output=True,text=True);assert a.returncode==0,a.stdout+a.stderr
(q/'apk-payload.json').write_text(json.dumps({'apk':str(p),'sha256':j['sha256'],'installedMatches':True,'payloadsCompared':names,'frozenDataVerified':True,'signatureVerified':True,'signatureResult':a.stdout},indent=2));print('APK signature, installed hash, paired payloads and unchanged data passed')
