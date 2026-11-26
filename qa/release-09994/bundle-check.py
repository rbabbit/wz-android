from pathlib import Path
import subprocess,os,json,hashlib,zipfile,struct,time
ROOT=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent;O=Path('C:/timerApp/releases/0.99.94')
START=time.monotonic();JAVA='C:/Program Files/Android/Android Studio/jbr/bin/java.exe';JAR='C:/timerApp/warzone-pad-94149414/bundletool-all-1.18.3.jar'
def run(name,args):
 p=subprocess.run(args,cwd=ROOT,capture_output=True,text=True);(Q/(name+'.txt')).write_text(p.stdout+'\n'+p.stderr)
 if p.returncode:raise RuntimeError(name+' failed: '+p.stderr[-1200:])
 return p.stdout
def bt(name,*args):return run(name,[JAVA,'-Xmx4g','-jar',JAR,*args])
try:
 aab=O/'Warzone-2100-Android-0.99.94-GooglePlay.aab';apks=O/'Warzone-2100-Android-0.99.94-local.apks'
 bt('bundle-validation','validate','--bundle='+str(aab))
 config=bt('bundle-config','dump','config','--bundle='+str(aab));assert 'PAGE_ALIGNMENT_16K' in config
 for module in ['base','warzone_data']:
  bt('manifest-'+module,'dump','manifest','--bundle='+str(aab),'--module='+module)
 assert 'install-time' in (Q/'manifest-warzone_data.txt').read_text()
 assert 'REQUEST_INSTALL_PACKAGES' not in (Q/'manifest-base.txt').read_text()
 run('bundle-signature',['C:/Program Files/Android/Android Studio/jbr/bin/jarsigner.exe','-verify',str(aab)])
 sign=run('bundle-certificate',['C:/Program Files/Android/Android Studio/jbr/bin/keytool.exe','-printcert','-jarfile',str(aab)])
 assert 'D1:69:EF:74:37:7C:F7:95:54:40:7B:0D:53:84:73:D0:76:03:26:C0:C6:B3:94:28:A4:B6:67:2E:74:1A:44:DE' in sign
 # The upload certificate is replaced by Google Play. Local generated APKs use
 # the existing emulator signer to preserve its saved games across both channels.
 if not apks.exists():
  bt('build-apks','build-apks','--bundle='+str(aab),'--output='+str(apks),'--ks=C:/Users/punke/.android/debug.keystore','--ks-key-alias=androiddebugkey','--ks-pass=pass:android','--key-pass=pass:android','--mode=default')
 sizes={}
 for label,extra in [('total',[]),('base',['--modules=base']),('data',['--modules=warzone_data'])]:
  report=Q/('size-'+label+'.txt')
  raw=report.read_text().split('\n\n')[0] if report.exists() else bt('size-'+label,'get-size','total','--apks='+str(apks),*extra)
  lines=raw.strip().splitlines();values=[int(x) for x in lines[-1].split(',')[-2:]];sizes[label]={'minBytes':values[0],'maxBytes':values[1]}
 assert sizes['base']['maxBytes']<500_000_000 and sizes['total']['maxBytes']<4_000_000_000
 libraries=[]
 with zipfile.ZipFile(aab) as z:
  assert not any(n.endswith('.wav') and '/maze-voice/' in n for n in z.namelist())
  assert len([n for n in z.namelist() if '/maze-voice/' in n and n.endswith('.ogg')])==138
  for n in z.namelist():
   if n.endswith('.so'):
    d=z.read(n);assert d[:4]==b'\x7fELF';little=d[5]==1;order='<' if little else '>';bits=d[4]
    if bits==2:off=struct.unpack_from(order+'Q',d,32)[0];entry,num=struct.unpack_from(order+'HH',d,54);fmt=order+'IIQQQQQQ'
    else:off=struct.unpack_from(order+'I',d,28)[0];entry,num=struct.unpack_from(order+'HH',d,42);fmt=order+'IIIIIIII'
    align=[]
    for i in range(num):
     h=struct.unpack_from(fmt,d,off+i*entry)
     if h[0]==1:align.append(h[7])
    required='/arm64-v8a/' in n or '/x86_64/' in n
    if required:assert min(align)>=16384,(n,align)
    libraries.append({'path':n,'loadSegmentAlignments':align,'requires16K':required})
 sizes['dataIncludesDependentBase']=True
 sizes['assetPackOnlyEstimateBytes']=sizes['total']['maxBytes']-sizes['base']['maxBytes']
 assert sizes['assetPackOnlyEstimateBytes']<1_500_000_000
 with aab.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 result={'passed':True,'aabSHA256':sha,'versionName':'0.99.94','versionCode':95000194,'compressedDownloadEstimate':sizes,'pageAlignment16K':True,'nativeELFAlignment':libraries,'installTimePack':True,'playDirectUpdaterAbsent':True,'publisherCertificateMatches':True,'narrationOGGs':138,'localAPKSigner':'existing emulator signer; publisher-signed delivery AAB unchanged','playConsoleUpload':False}
 (Q/'bundle-check.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
finally:
 p=Q/'budget.json';b=json.loads(p.read_text());b['stages'].append({'stage':'bundle structural/signature/size/native checks and APK-set generation','seconds':time.monotonic()-START});b['usedSeconds']=sum(x['seconds'] for x in b['stages']);p.write_text(json.dumps(b,indent=2))
