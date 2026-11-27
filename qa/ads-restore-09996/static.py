from pathlib import Path
import json,zipfile,subprocess,sys
q=Path('qa/ads-restore-09996');a=Path(json.loads((q/'build.json').read_text())['apk']);b=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.95-Maps-Header-Test.apk')
with zipfile.ZipFile(a) as x,zipfile.ZipFile(b) as y:
 p=lambda z:{i.filename:(i.CRC,i.file_size) for i in z.infolist() if i.filename.startswith(('assets/','lib/')) and not i.filename.startswith('assets/dexopt/')}
 assert p(x)==p(y)
 (q/'payload.json').write_text(json.dumps({'artworkAudioGameDataAndNativeLibrariesUnchanged':True,'entriesCompared':len(p(x))},indent=2))
sdk=Path('C:/Users/punke/AppData/Local/Android/Sdk/build-tools/36.1.0');r=subprocess.run([str(sdk/'apksigner.bat'),'verify','--verbose','--print-certs',str(a)],capture_output=True,text=True);assert r.returncode==0,r.stderr;assert '4499efe00477c7c724c06a1dd96f935864548665c13ab5e2bd0a9c0f83f7cb15' in r.stdout;(q/'signature.txt').write_text(r.stdout);print('Payload and normal signing identity verified')


