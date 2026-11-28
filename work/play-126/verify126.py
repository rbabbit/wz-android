"""Focused bundle/signing/asset-pack checks; no emulator or gameplay runs."""
from pathlib import Path
from hashlib import file_digest
import json,os,re,shutil,struct,subprocess,zipfile
ROOT=Path.cwd();Q=ROOT/'work/play-126';b=json.loads((Q/'BUILD.json').read_text());aab=Path(b['AAB'])
JAVA=Path('C:/Program Files/Android/Android Studio/jbr/bin');JAR='C:/timerApp/warzone-pad-94149414/bundletool-all-1.18.3.jar'
def run(label,command):
 p=subprocess.run(command,cwd=ROOT,capture_output=True,text=True);(Q/(label+'.txt')).write_text(p.stdout+'\n'+p.stderr)
 if p.returncode:raise RuntimeError(label+' failed; see recorded output')
 return p.stdout
def bt(label,*args):return run(label,[str(JAVA/'java.exe'),'-Xmx4g','-jar',JAR,*args])
bt('bundle-validation','validate','--bundle='+str(aab))
config=bt('bundle-config','dump','config','--bundle='+str(aab));assert 'PAGE_ALIGNMENT_16K' in config
base=bt('manifest-base','dump','manifest','--bundle='+str(aab),'--module=base')
pack=bt('manifest-warzone_data','dump','manifest','--bundle='+str(aab),'--module=warzone_data')
assert 'install-time' in pack and 'warzone_data' in pack
assert 'com.rbabbit.warzonetowers.lab' in base and '95000226' in base and '0.99.126' in base
assert 'REQUEST_INSTALL_PACKAGES' not in base and 'AppUpdateProvider' not in base
sig=run('bundle-signature',[str(JAVA/'jarsigner.exe'),'-verify',str(aab)]);assert 'jar verified' in sig.lower()
cert=run('bundle-certificate',[str(JAVA/'keytool.exe'),'-printcert','-jarfile',str(aab)])
assert 'D1:69:EF:74:37:7C:F7:95:54:40:7B:0D:53:84:73:D0:76:03:26:C0:C6:B3:94:28:A4:B6:67:2E:74:1A:44:DE' in cert
prior=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.125-Multiplayer-Slots-Test.apk')
with zipfile.ZipFile(prior) as old,zipfile.ZipFile(aab) as new:
 expected={i.filename[len('assets/'):]: (i.file_size,i.CRC) for i in old.infolist() if i.filename.startswith('assets/') and not i.filename.startswith('assets/dexopt/') and not i.is_dir()}
 actual={};counts={};compressed={};raw={};libraries=[]
 for i in new.infolist():
  module=i.filename.split('/')[0];compressed[module]=compressed.get(module,0)+i.compress_size;raw[module]=raw.get(module,0)+i.file_size
  if '/assets/' in i.filename and not i.is_dir():
   path=i.filename.split('/assets/',1)[1]
   if path.startswith('dexopt/'):continue
   assert path not in actual;actual[path]=(i.file_size,i.CRC);counts[module]=counts.get(module,0)+1
  if i.filename.endswith('.so') and ('/arm64-v8a/' in i.filename or '/x86_64/' in i.filename):
   data=new.read(i);order='<' if data[5]==1 else '>';assert data[4]==2
   off=struct.unpack_from(order+'Q',data,32)[0];entry,num=struct.unpack_from(order+'HH',data,54);align=[]
   for n in range(num):
    h=struct.unpack_from(order+'IIQQQQQQ',data,off+n*entry)
    if h[0]==1:align.append(h[7])
   assert align and min(align)>=16384;libraries.append(i.filename)
 assert expected==actual,'Runtime asset metadata differs from the accepted125 APK'
 assert counts.get('warzone_data',0)>0 and counts.get('base',0)>0
 assert compressed['base']<500_000_000 and raw['warzone_data']<1_500_000_000
build=(ROOT/'app/build/generated/source/buildConfig/release/com/rbabbit/blocknight/warzone/BuildConfig.java').read_text()
assert 'MONETISATION_TEST = false' in build and 'PLAY_STORE_BUILD = true' in build and 'MONETISATION_ENABLED = true' in build
with aab.open('rb') as f:assert file_digest(f,'sha256').hexdigest()==b['sha256']
dest=Path.home()/'Downloads'/aab.name
assert not dest.exists(),'Preserving previous Downloads artifact'
os.link(aab,dest)
record={**b,'deliveryAAB':str(dest),'bundleValidationPassed':True,'signatureMatchesExistingPlayUploadKey':True,'installTimePADVerified':True,'assetsMatch125ByCRCAndSize':len(actual),'assetsPerModule':counts,'compressedModuleBytes':compressed,'uncompressedModuleBytes':raw,'sizeCheck':'ZIP module sizes only; no new bundletool network-download estimate','pageAlignment16K':True,'aligned64BitLibraries':libraries,'directAPKUpdaterExcluded':True,'runtimeTestsRun':False,'GooglePlayUploadPerformed':False}
(Q/'DELIVERY.json').write_text(json.dumps(record,indent=2));(aab.parent/'DELIVERY.json').write_text(json.dumps(record,indent=2))
sums=b['sha256']+'  '+aab.name+'\n';(aab.parent/'SHA256SUMS.txt').write_text(sums);dest.with_suffix('.aab.sha256').write_text(sums)
notes=f'''Warzone 2100 Android Google Play bundle
Version: 0.99.126 (95000226)
Application: com.rbabbit.warzonetowers.lab
File: {aab.name}
SHA-256: {b['sha256']}

Signed with the retained Google Play upload key. Uses live AdMob IDs and install-time Play Asset Delivery (warzone_data); upload this single AAB and Google Play generates the split packages.
Contains the accepted 0.99.125 game/UI assets with a version bump and existing Play-specific update integration. Bundle validation, signature, asset split, asset metadata and 64-bit 16KB alignment checks passed. No new gameplay/emulator runs or Google Play Console upload were performed. Prior APK/AAB/source and the published VPS feed remain unchanged.
Source baseline: GitHub rbabbit/wz-android commit c1ba784d1b4a540301723e48a84e240714c8aa0e, plus the local app/build.gradle.kts version-only bump to126.
'''
(aab.parent/'README.txt').write_text(notes);(Path.home()/'Downloads'/'Warzone-2100-Android-0.99.126-GooglePlay-README.txt').write_text(notes)
print(json.dumps(record,indent=2))
