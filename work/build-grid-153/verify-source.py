from pathlib import Path
import zipfile,hashlib,json
Q=Path(__file__).resolve().parent
O=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs')
p=O/'Warzone-2100-Android-0.99.153-Build-Grid-Test-Source.zip'
with zipfile.ZipFile(p)as z:
 manifest=json.loads(z.read('BUILD-GRID-153-SOURCE-MANIFEST.json'))
 for name,sha in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha,name
 matched=json.loads((Q/'APK-SOURCE-MATCH.json').read_text())
 for item in matched['assets']:
  assert hashlib.sha256(z.read(item['path'])).hexdigest()==item['sha256'],item['path']
 assert not any(n.lower().endswith(('.keystore','.jks')) for n in z.namelist()),'Signing material must be excluded'
 assert z.testzip()is None,'Archive CRC check failed'
 count=len(z.namelist())
def digest(path):
 h=hashlib.sha256()
 with path.open('rb')as stream:
  for block in iter(lambda:stream.read(8*1024*1024),b''):h.update(block)
 return h.hexdigest()
apk=O/'Warzone-2100-Android-0.99.153-Build-Grid-Test.apk'
apkSha=digest(apk);assert apkSha==json.loads((Q/'BUILD-r16.json').read_text())['sha256']
sourceSha=digest(p)
(O/'CHECKSUMS-0.99.153.txt').write_text(apkSha+'  '+apk.name+'\n'+sourceSha+'  '+p.name+'\n')
(Q/'SOURCE-VERIFIED.json').write_text(json.dumps({'bytes':p.stat().st_size,'entries':count,'overlayFilesVerified':len(manifest),'allArchiveCRCsVerified':True,'signingMaterialExcluded':True,'sha256':sourceSha},indent=2))
print('Complete source archive verified:',count,'entries;',len(manifest),'overlaid files;',sourceSha)
