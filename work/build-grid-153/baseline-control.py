"""Diagnostic152 comparison without uninstalling or resetting retained data."""
from pathlib import Path
import zipfile,struct,subprocess,os,hashlib,json
Q=Path(__file__).resolve().parent
source=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs/Warzone-2100-Android-0.99.152-Research-UI-Test.apk')
raw=Q/'DIAGNOSTIC-152-same-version-unsigned.apk';aligned=Q/'DIAGNOSTIC-152-same-version-aligned.apk';apk=Q/'DIAGNOSTIC-152-same-version.apk'
with zipfile.ZipFile(source) as old,zipfile.ZipFile(raw,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as new:
 for e in old.infolist():
  if e.filename.startswith('META-INF/') and e.filename.upper().endswith(('.SF','.RSA','.DSA','.EC','.MF')):continue
  data=old.read(e)
  if e.filename=='AndroidManifest.xml':
   before=struct.pack('<I',95000261);after=struct.pack('<I',95000262)
   assert data.count(before)==1
   data=data.replace(before,after)
  new.writestr(e,data)
sdk=Path('C:/Users/punke/AppData/Local/Android/Sdk/build-tools/36.1.0');java='C:/Program Files/Android/Android Studio/jbr/bin/java.exe'
subprocess.run([str(sdk/'zipalign.exe'),'-f','-p','4',str(raw),str(aligned)],check=True)
password=os.environ.pop('QA_NORMAL_KEYSTORE_PASSWORD','android')
r=subprocess.run([java,'-jar',str(sdk/'lib/apksigner.jar'),'sign','--ks','C:/Users/punke/.android/debug.keystore','--ks-key-alias','AndroidDebugKey','--ks-pass','stdin','--key-pass','stdin','--out',str(apk),str(aligned)],input=password+'\n'+password+'\n',capture_output=True,text=True)
password=None;assert r.returncode==0,r.stderr
with zipfile.ZipFile(source) as old,zipfile.ZipFile(apk) as new:
 changed=[e.filename for e in old.infolist() if not e.filename.startswith('META-INF/') and old.read(e)!=new.read(e.filename)]
 assert changed==['AndroidManifest.xml'],changed
(Q/'BASELINE-CONTROL.json').write_text(json.dumps({'apk':str(apk),'baseline':str(source),'changedEntries':changed,'change':'versionCode only95000261→95000262; exact152 assets and code','sha256':hashlib.sha256(apk.read_bytes()).hexdigest(),'diagnosticOnly':True},indent=2))
print('Diagnostic152 control signed; only manifest versionCode changed')
