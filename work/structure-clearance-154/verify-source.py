from pathlib import Path
import json,zipfile,hashlib
Q=Path(__file__).resolve().parent
O=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs')
p=O/'Warzone-2100-Android-0.99.154-Structure-Clearance-Test-Source.zip'
with zipfile.ZipFile(p)as z:
 manifest=json.loads(z.read('STRUCTURE-CLEARANCE-154-SOURCE-MANIFEST.json'))
 for name,sha in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha,name
 for item in json.loads((Q/'APK-SOURCE-MATCH.json').read_text())['assets']:
  assert hashlib.sha256(z.read(item['path'])).hexdigest()==item['sha256'],item['path']
 assert not any(n.lower().endswith(('.keystore','.jks'))for n in z.namelist())
 assert z.testzip()is None
 entries=len(z.namelist())
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
apk=O/'Warzone-2100-Android-0.99.154-Structure-Clearance-Test.apk';a=digest(apk);assert a==json.loads((Q/'BUILD-r3.json').read_text())['sha256'];s=digest(p)
(O/'CHECKSUMS-0.99.154.txt').write_text(a+'  '+apk.name+'\n'+s+'  '+p.name+'\n')
v={'entries':entries,'overlaidFilesVerified':len(manifest),'allArchiveCRCsVerified':True,'signingKeysExcluded':True,'bytes':p.stat().st_size,'sha256':s}
(Q/'SOURCE-VERIFIED.json').write_text(json.dumps(v,indent=2));(O/'Structure-Clearance-0.99.154-Source-Verified.json').write_text(json.dumps(v,indent=2))
print('Complete source verified:',entries,'entries;',s)
