from pathlib import Path
import importlib.util,json,base64,hashlib
r=Path.cwd();q=r/'work/publication-125';out=Path('C:/timerApp/releases/0.99.125-publication');sf=out/'sourceforge';sf.mkdir(exist_ok=True)
rows=json.loads((q/'sf-assets.json').read_text());old=next(a for a in rows if a['name']=='SOURCE-README.txt');new=sf/'SOURCE-INSTRUCTIONS.txt';new.write_bytes(Path(old['path']).read_bytes());old.update(name=new.name,path=str(new))
sums=sf/'SHA256SUMS.txt';sums.write_text(''.join(a['sha256']+'  '+a['name']+'\n' for a in rows if a['name']!='SHA256SUMS.txt'));next(a for a in rows if a['name']=='SHA256SUMS.txt').update(path=str(sums),bytes=sums.stat().st_size,sha256=hashlib.sha256(sums.read_bytes()).hexdigest());(q/'sf-assets.json').write_text(json.dumps(rows,indent=2))
spec=importlib.util.spec_from_file_location('v',q/'publish-vps.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
code='''from pathlib import Path
import importlib.util,subprocess,sys,json,base64,hashlib,shlex
req=json.loads(sys.stdin.readline());spec=importlib.util.spec_from_file_location('sf','/opt/wz2100-sourceforge/wz2100_sourceforge.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);folder=m.SF_DIR+'/0.99.125'
subprocess.run(['sftp',*m.SSH_OPTIONS,'-b','-',m.SF_REMOTE],input='rename '+folder+'/SOURCE-README.txt '+folder+'/SOURCE-INSTRUCTIONS.txt\\n',text=True,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
p=Path(req['stage'])/'SOURCEFORGE-SHA256SUMS.txt';data=base64.b64decode(req['data']);assert hashlib.sha256(data).hexdigest()==req['sha256'];p.write_bytes(data)
rsync=['rsync','--timeout=120','--no-motd','-e',shlex.join(['ssh',*m.SSH_OPTIONS])];subprocess.run([*rsync,'--checksum','--perms','--chmod=F644',str(p),m.SF_REMOTE+':'+folder+'/SHA256SUMS.txt'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
print(json.dumps({'renamedInstructions':True,'releaseReadme':'README.md','sourceforgeChecksumManifestCorrected':True}))'''
x=v.remote(code,{'stage':json.loads((q/'vps-staging.json').read_text())['staging'],'data':base64.b64encode(sums.read_bytes()).decode(),'sha256':hashlib.sha256(sums.read_bytes()).hexdigest()});(q/'sourceforge-readme-selection.json').write_text(json.dumps(x,indent=2));print(json.dumps(x))
