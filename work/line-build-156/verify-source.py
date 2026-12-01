from pathlib import Path
import zipfile,json,hashlib
Q=Path(__file__).resolve().parent;R=Q.parents[1]
O=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs')
source=O/'Warzone-2100-Android-0.99.156-Line-Build-Test-Source.zip'
apk=O/'Warzone-2100-Android-0.99.156-Line-Build-Test.apk'
with zipfile.ZipFile(source)as z,zipfile.ZipFile(apk)as a:
 manifest=json.loads(z.read('LINE-BUILD-156-SOURCE-MANIFEST.json'))
 for name,sha in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha,name
 for row in json.loads((Q/'APK-SOURCE-MATCH.json').read_text())['changedAssets']:
  assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256'],row['path']
  assert z.read(row['path'])==a.read(row['path'].removeprefix('app/src/main/'))
 for name in json.loads((Q/'APK-SOURCE-MATCH.json').read_text())['nativeAndCacheEntries']:
  if name.endswith('.wasm'):
   candidates=[root+name for root in ['app/src/main/','warzone-data/src/main/']]
   expected=hashlib.sha256(a.read(name)).hexdigest()
   assert any(p in z.namelist()and hashlib.sha256(z.read(p)).hexdigest()==expected for p in candidates),name
 assert len(z.namelist())==len(set(z.namelist())),'Duplicate source entries'
 assert not any(n.lower().endswith(('.jks','.keystore'))for n in z.namelist())
 print('Exact packaged UI/native source matched; checking complete archive CRCs',flush=True)
 assert z.testzip()is None;entries=len(z.namelist())
def sha(p):
 with p.open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
apkh=sha(apk);assert apkh==json.loads((Q/'INSTALLED.json').read_text())['sha256'];srch=sha(source)
(O/'CHECKSUMS-0.99.156.txt').write_text(apkh+'  '+apk.name+'\n'+srch+'  '+source.name+'\n')
record={'entries':entries,'bytes':source.stat().st_size,'sha256':srch,'overlaidFilesVerified':len(manifest),'allArchiveCRCsVerified':True,'packagedUiAndNativeAssetsMatched':True,'signingKeysExcluded':True,'apkSHA256':apkh}
(Q/'SOURCE-VERIFIED.json').write_text(json.dumps(record,indent=2));(O/'Line-Build-0.99.156-Source-Verified.json').write_text(json.dumps(record,indent=2));print('PASS complete matching source '+srch,flush=True)
