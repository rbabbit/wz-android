from pathlib import Path
import importlib.util,json,sys,subprocess
R=Path.cwd();Q=R/'work/publication-142';s=importlib.util.spec_from_file_location('v',R/'work/publication-128/publish-vps.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
stage=json.loads((Q/'vps-staging.json').read_text())['staging']
common='''from pathlib import Path
import json,sys,importlib.util,subprocess,hashlib,shlex,zipfile
x=json.loads(sys.stdin.readline());stage=Path(x['stage']);assert stage.parent==Path('/srv/wz2100/.update-staging') and stage.name.startswith('099142-') and stage.resolve()==stage
s=importlib.util.spec_from_file_location('sf','/opt/wz2100-sourceforge/wz2100_sourceforge.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
'''
if sys.argv[1]=='base':
    code=common+'''base=stage/'source140.zip'
assert not base.exists()
remote=m.SF_DIR+'/0.99.140/Warzone-2100-Android-0.99.140-Complete-Source.zip'
p=subprocess.run(['sftp',*m.SSH_OPTIONS,'-b','-',m.SF_REMOTE],input='get '+remote+' '+str(base)+'\\n',text=True,capture_output=True)
if p.returncode:raise RuntimeError('Source140 retrieval failed: '+p.stderr[-500:])
assert hashlib.file_digest(base.open('rb'),'sha256').hexdigest()=='b578a428ee4baa6a0d8ba0b170167a8da7d8b8f46c25ea7b88d54388098630c7'
print(json.dumps({'baseDownloadedAndHashVerified':True,'bytes':base.stat().st_size}))
'''
    record=v.remote(code,{'stage':stage});(Q/'source-base-verified.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
elif sys.argv[1]=='publish':
    assert (Q/'source-base-verified.json').exists()
    subprocess.run(['scp',*v.OPTIONS,str(Q/'source-delta.zip'),v.HOST+':'+stage+'/source-delta.zip'],check=True)
    code=common+'''base=stage/'source140.zip';target=stage/'source142.zip';assert not target.exists()
with zipfile.ZipFile(stage/'source-delta.zip') as patch,base.open('rb') as source,target.open('xb') as out:
 manifest=json.loads(patch.read('manifest.json'));h=hashlib.sha256()
 for part in manifest['parts']:
  if 'baseOffset' in part:
   source.seek(part['baseOffset']);left=part['length']
   while left:
    data=source.read(min(4*1024*1024,left));assert data;out.write(data);h.update(data);left-=len(data)
  else:
   data=patch.read(part['blob']);assert len(data)==part['length'];out.write(data);h.update(data)
 assert h.hexdigest()==manifest['targetSHA256'] and out.tell()==manifest['targetBytes']
name='Warzone-2100-Android-0.99.142-Complete-Source.zip';folder=m.SF_DIR+'/0.99.142'
rsync=['rsync','--timeout=120','--no-motd','-e',shlex.join(['ssh',*m.SSH_OPTIONS])]
dest=m.SF_REMOTE+':'+folder+'/'+name
subprocess.run([*rsync,'--ignore-existing','--partial-dir=.rsync-partial','--perms','--chmod=F644',str(target),dest],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
check=subprocess.run([*rsync,'--checksum','--dry-run','--out-format=%i',str(target),dest],check=True,text=True,capture_output=True);assert not check.stdout.strip()
print(json.dumps({'sourceUploaded':True,'bytes':target.stat().st_size,'sha256':manifest['targetSHA256'],'sourceName':name,'exactLocalArchiveReconstructed':True,'base140Preserved':True,'rsyncChecksumsVerified':True}))
'''
    record=v.remote(code,{'stage':stage});(Q/'sourceforge-source-uploaded.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
