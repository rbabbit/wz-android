from pathlib import Path
import zipfile,hashlib,json,zlib,subprocess,time,os
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent;O=Path('C:/timerApp/releases/0.99.94');start=time.monotonic()
os.environ['JAVA_HOME']='C:/Program Files/Android/Android Studio/jbr'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
try:
 web=O/'Warzone-2100-Android-0.99.94-Web.apk';aab=O/'Warzone-2100-Android-0.99.94-GooglePlay.aab'
 with zipfile.ZipFile(web) as w,zipfile.ZipFile(aab) as a,zipfile.ZipFile('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.93-Maze-Voice-Test.apk') as old:
  oldpayload={n:(e.CRC,e.file_size) for n in old.namelist() if n.startswith(('assets/','res/','lib/')) and not n.startswith('assets/dexopt/') for e in [old.getinfo(n)]}
  payload={n:(e.CRC,e.file_size) for n in w.namelist() if n.startswith(('assets/','res/','lib/')) and not n.startswith('assets/dexopt/') for e in [w.getinfo(n)]}
  assert payload==oldpayload,'Version-only Web build changed existing payload'
  combined={n.split('/',1)[1]:(e.CRC,e.file_size) for n in a.namelist() if '/assets/' in n and '/assets/dexopt/' not in n for e in [a.getinfo(n)]}
  assets={n:(e.CRC,e.file_size) for n in w.namelist() if n.startswith('assets/') and not n.startswith('assets/dexopt/') for e in [w.getinfo(n)]}
  assert combined==assets,'Play split assets differ from checked website build'
  count=0
  for root in [R/'app/src/main/assets',R/'warzone-data/src/main/assets']:
   for p in root.rglob('*'):
    if not p.is_file():continue
    n='assets/'+p.relative_to(root).as_posix();crc=0
    with p.open('rb') as f:
     while b:=f.read(4*1024*1024):crc=zlib.crc32(b,crc)
    assert assets[n]==(crc,p.stat().st_size),n
    count+=1
 tools=Path('C:/Users/punke/AppData/Local/Android/Sdk/build-tools/37.0.0')
 p=subprocess.run([str(tools/'apksigner.bat'),'verify','--verbose','--print-certs',str(web)],capture_output=True,text=True);(Q/'web-signature.txt').write_text(p.stdout+p.stderr);assert p.returncode==0
 signer='4499efe00477c7c724c06a1dd96f935864548665c13ab5e2bd0a9c0f83f7cb15';assert signer in p.stdout
 p=subprocess.run([str(tools/'zipalign.exe'),'-c','-P','16','4',str(web)],capture_output=True,text=True);(Q/'web-alignment.txt').write_text(p.stdout+p.stderr);assert p.returncode==0
 p=subprocess.run([str(tools/'aapt2.exe'),'dump','badging',str(web)],capture_output=True,text=True);(Q/'web-badging.txt').write_text(p.stdout+p.stderr);assert p.returncode==0 and "versionCode='95000194'" in p.stdout and "versionName='0.99.94'" in p.stdout
 result={'passed':True,'candidateAPK_SHA256':sha(web),'bytes':web.stat().st_size,'versionCode':95000194,'versionName':'0.99.94','applicationId':'com.rbabbit.warzonetowers.lab','certificateSHA256':signer,'playStoreBuild':False,'allSourceAssetsMatchAPK':True,'assetCount':count,'playAABAssetsMatchWebAPK':True,'webPayloadMatchesAccepted093':True,'APK16KZipAlignment':True,'aabSHA256':sha(aab)}
 (Q/'integrity.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
finally:
 p=Q/'budget.json';b=json.loads(p.read_text());b['stages'].append({'stage':'artifact/source CRC, signer and alignment checks','seconds':time.monotonic()-start});b['usedSeconds']=sum(x['seconds'] for x in b['stages']);p.write_text(json.dumps(b,indent=2))
