from pathlib import Path
import importlib.util,json,base64
r=Path.cwd();q=r/'work/publication-128';spec=importlib.util.spec_from_file_location('v',q/'publish-vps.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
rows=json.loads((q/'sf-assets.json').read_text());stage=json.loads((q/'vps-staging.json').read_text())['staging'];small=[{**a,'data':base64.b64encode(Path(a['path']).read_bytes()).decode()} for a in rows if a['bytes']<1_000_000]
code='''from pathlib import Path
import importlib.util,subprocess,json,sys,base64,hashlib,shlex
req=json.loads(sys.stdin.readline());stage=Path(req['stage']);assert stage.parent==Path('/srv/wz2100/.update-staging') and stage.name.startswith('099128-') and stage.resolve()==stage
spec=importlib.util.spec_from_file_location('sf','/opt/wz2100-sourceforge/wz2100_sourceforge.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
folder=m.SF_DIR+'/0.99.128';subprocess.run(['sftp',*m.SSH_OPTIONS,'-b','-',m.SF_REMOTE],input='-mkdir '+folder+'\\ncd '+folder+'\\n',text=True,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
items=[{'name':'Warzone-2100-Android-0.99.128.apk','local':str(stage/'candidate.apk')}]
for row in req['small']:
 name=row['name'];assert '/' not in name and '..' not in name;data=base64.b64decode(row['data']);assert hashlib.sha256(data).hexdigest()==row['sha256'];p=stage/name;p.write_bytes(data);items.append({'name':name,'local':str(p)})
rsync=['rsync','--timeout=120','--no-motd','-e',shlex.join(['ssh',*m.SSH_OPTIONS])]
for row in items:
 target=m.SF_REMOTE+':'+folder+'/'+row['name'];subprocess.run([*rsync,'--ignore-existing','--partial-dir=.rsync-partial','--perms','--chmod=F644',row['local'],target],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 check=subprocess.run([*rsync,'--checksum','--dry-run','--out-format=%i',row['local'],target],check=True,text=True,capture_output=True);assert not check.stdout.strip(),row['name']
print(json.dumps({'uploaded':True,'version':'0.99.128','directory':folder,'README':'README.md','files':[x['name'] for x in items],'rsyncChecksumsVerified':True}))'''
x=v.remote(code,{'stage':stage,'small':small});(q/'sourceforge-files-uploaded.json').write_text(json.dumps(x,indent=2));print(json.dumps(x,indent=2))
