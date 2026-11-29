from pathlib import Path
import importlib.util,json,hashlib,base64,sys,subprocess,shlex,uuid
R=Path.cwd();Q=R/'work/publication-130';s=importlib.util.spec_from_file_location('v',R/'work/publication-128/publish-vps.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
d=json.loads((R/'work/direct-data-130/DELIVERY.json').read_text());stage=json.loads((Q/'vps-staging.json').read_text())['staging']
README='''# Warzone 2100 Android 0.99.130

Small installer:287 MB. The first launch downloads665 MiB of game data. Press Download data on the startup screen; pause/resume is supported, and every file is verified before play. After setup, offline modes work without another download. Game data is already hosted on VPS and mirrored on SourceForge.

This is the exact small APK tested and approved by the user. It retains the existing direct-APK signing certificate for in-place updates, the multiplayer connection fixes, Slots/chat/wheels and original Home design. Previous releases remain available.

The separate Google Play AAB contains all data through install-time Play Asset Delivery; it does not use the startup downloader.

Files: Warzone-2100-Android-0.99.130.apk, the matching Complete-Source.zip, VERIFICATION.json and SHA256SUMS.txt.

APK SHA256:6c85fbb7396224393a23090585d768b9a008abb3688e4546643646601b193c40
APK bytes:287381144
Complete source SHA256:154f5934ba658eadc98667197918b2058517d9157bc42b94c1746b8069c84ecc
'''
(Q/'README.md').write_text(README)
small=[]
for name,p in [('README.md',Q/'README.md'),('VERIFICATION.json',R/'work/direct-data-130/VERIFICATION.json')]:
 b=p.read_bytes();small.append({'name':name,'data':base64.b64encode(b).decode(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
hashes=d['smallAPK']['sha256']+'  Warzone-2100-Android-0.99.130.apk\n'+d['completeSourceSHA256']+'  Warzone-2100-Android-0.99.130-Complete-Source.zip\n'+''.join(x['sha256']+'  '+x['name']+'\n' for x in small)
b=hashes.encode();small.append({'name':'SHA256SUMS.txt','data':base64.b64encode(b).decode(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()});(Q/'SHA256SUMS.txt').write_text(hashes)
CODE=r'''
from pathlib import Path
import importlib.util,subprocess,json,sys,base64,hashlib,shlex
x=json.loads(sys.stdin.readline());stage=Path(x['stage']);assert stage.parent==Path('/srv/wz2100/.update-staging') and stage.name.startswith('099130-') and stage.resolve()==stage
spec=importlib.util.spec_from_file_location('sf','/opt/wz2100-sourceforge/wz2100_sourceforge.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
folder=m.SF_DIR+'/0.99.130';subprocess.run(['sftp',*m.SSH_OPTIONS,'-b','-',m.SF_REMOTE],input='-mkdir '+folder+'\ncd '+folder+'\n',text=True,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
apk=stage/'candidate.apk';assert apk.stat().st_size==287381144 and hashlib.file_digest(apk.open('rb'),'sha256').hexdigest()==x['APKHash']
items=[{'name':'Warzone-2100-Android-0.99.130.apk','local':str(apk)}]
for row in x['small']:
 assert '/' not in row['name'] and '..' not in row['name'];b=base64.b64decode(row['data']);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'];p=stage/row['name'];p.write_bytes(b);items.append({'name':row['name'],'local':str(p)})
rsync=['rsync','--timeout=120','--no-motd','-e',shlex.join(['ssh',*m.SSH_OPTIONS])]
for row in items:
 target=m.SF_REMOTE+':'+folder+'/'+row['name'];subprocess.run([*rsync,'--ignore-existing','--partial-dir=.rsync-partial','--perms','--chmod=F644',row['local'],target],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 check=subprocess.run([*rsync,'--checksum','--dry-run','--out-format=%i',row['local'],target],check=True,text=True,capture_output=True);assert not check.stdout.strip(),row['name']
print(json.dumps({'uploaded':True,'version':'0.99.130','files':[r['name'] for r in items],'APKBytes':287381144,'sha256':x['APKHash'],'rsyncChecksumsVerified':True,'READMEUploaded':True}))
'''
if sys.argv[1]=='apk':
 record=v.remote(CODE,{'stage':stage,'small':small,'APKHash':d['smallAPK']['sha256']});(Q/'sourceforge-files-uploaded.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
elif sys.argv[1]=='source':
 REMOTE=r'''
from pathlib import Path
import importlib.util,subprocess,json,sys,hashlib,shlex,uuid
x=json.loads(sys.stdin.buffer.readline());spec=importlib.util.spec_from_file_location('sf','/opt/wz2100-sourceforge/wz2100_sourceforge.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
folder=m.SF_DIR+'/0.99.130';name='Warzone-2100-Android-0.99.130-Complete-Source.zip';temporary='.'+name+'.upload-'+uuid.uuid4().hex
check=subprocess.run(['sftp',*m.SSH_OPTIONS,'-b','-',m.SF_REMOTE],input='ls '+folder+'/'+name+'\n',text=True,capture_output=True)
assert check.returncode!=0,'Source already exists; refusing overwrite'
p=subprocess.Popen(['ssh',*m.SSH_OPTIONS,m.SF_REMOTE,'scp -t '+shlex.quote(folder)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def ack():
 if p.stdout.read(1)!=b'\0':raise RuntimeError('Source transfer acknowledgement failed')
ack();p.stdin.write(('C0644 '+str(x['bytes'])+' '+temporary+'\n').encode());p.stdin.flush();ack();print(json.dumps({'ready':True}),flush=True)
whole=hashlib.sha256();left=x['bytes']
while left:
 b=sys.stdin.buffer.read(min(4*1024*1024,left));assert b,'Source stream ended early';p.stdin.write(b);whole.update(b);left-=len(b)
assert whole.hexdigest()==x['sha256'];p.stdin.write(b'\0');p.stdin.flush();ack();p.stdin.close();p.stdout.close();assert p.wait(timeout=120)==0
rename=subprocess.run(['sftp',*m.SSH_OPTIONS,'-b','-',m.SF_REMOTE],input='rename '+folder+'/'+temporary+' '+folder+'/'+name+'\n',text=True,capture_output=True);assert rename.returncode==0
print(json.dumps({'sourceUploaded':True,'bytes':x['bytes'],'sha256':whole.hexdigest(),'streamSHA256Verified':True,'sourceName':name}),flush=True)
'''
 encoded=base64.b64encode(REMOTE.encode()).decode();command='python3 -c '+shlex.quote('import base64;exec(base64.b64decode('+repr(encoded)+'))')
 p=subprocess.Popen(['ssh',*v.OPTIONS,v.HOST,command],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 p.stdin.write((json.dumps({'bytes':d['completeSourceBytes'],'sha256':d['completeSourceSHA256']})+'\n').encode());p.stdin.flush();assert json.loads(p.stdout.readline())['ready']
 total=0;last=0;whole=hashlib.sha256()
 with Path(d['completeSource']).open('rb') as f:
  while b:=f.read(4*1024*1024):
   p.stdin.write(b);whole.update(b);total+=len(b)
   if total-last>=256*1024*1024:print('Matching source uploaded',round(total/1024**3,2),'GiB',flush=True);last=total
 assert total==d['completeSourceBytes'] and whole.hexdigest()==d['completeSourceSHA256'];p.stdin.close();record=json.loads(p.stdout.readline());assert p.wait(timeout=120)==0 and record['sourceUploaded'];(Q/'sourceforge-source-uploaded.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
else:raise RuntimeError('apk or source required')
