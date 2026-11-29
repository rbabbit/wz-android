"""Mirror immutable game data to SourceForge; no release default/APK/feed changes."""
from pathlib import Path
import importlib.util,json
R=Path.cwd();Q=R/'work/direct-data-130';spec=importlib.util.spec_from_file_location('v',R/'work/publication-128/publish-vps.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
code=r'''
from pathlib import Path
import importlib.util,subprocess,json,sys,shlex,hashlib
x=json.loads(sys.stdin.readline());spec=importlib.util.spec_from_file_location('sf','/opt/wz2100-sourceforge/wz2100_sourceforge.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
folder=m.SF_DIR+'/game-data/v1'
subprocess.run(['sftp',*m.SSH_OPTIONS,'-b','-',m.SF_REMOTE],input='-mkdir '+m.SF_DIR+'/game-data\n-mkdir '+folder+'\ncd '+folder+'\n',text=True,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
rsync=['rsync','--timeout=120','--no-motd','-e',shlex.join(['ssh',*m.SSH_OPTIONS])]
for e in x['files']:
 p=Path('/srv/wz2100/public/downloads/warzone/data-v1')/(e['sha256']+'.data')
 assert p.stat().st_size==e['bytes'] and hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==e['sha256']
 target=m.SF_REMOTE+':'+folder+'/'+p.name
 subprocess.run([*rsync,'--ignore-existing','--partial-dir=.rsync-partial','--perms','--chmod=F644',str(p),target],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 check=subprocess.run([*rsync,'--checksum','--dry-run','--out-format=%i',str(p),target],check=True,text=True,capture_output=True)
 assert not check.stdout.strip(),'Data mirror checksum differs'
print(json.dumps({'dataMirrored':True,'files':len(x['files']),'bytes':sum(e['bytes'] for e in x['files']),'rsyncChecksumsVerified':True,'APKFeedAndDefaultDownloadUntouched':True}))
'''
record=v.remote(code,json.loads((Q/'PAYLOAD.json').read_text()));(Q/'data-sourceforge-verified.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
