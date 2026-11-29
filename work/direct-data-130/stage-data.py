"""Publish immutable hash-named DATA only; never touches APK/update feed/site links."""
from pathlib import Path
import importlib.util,json,subprocess,uuid,hashlib
R=Path.cwd();Q=R/'work/direct-data-130'
spec=importlib.util.spec_from_file_location('v',R/'work/publication-128/publish-vps.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
payload=json.loads((Q/'PAYLOAD.json').read_text());run='data130-'+uuid.uuid4().hex
SETUP=r'''
from pathlib import Path
import json,sys,re,hashlib,shutil
x=json.loads(sys.stdin.readline());root=Path('/srv/wz2100/public/downloads/warzone/data-v1');stage=Path('/srv/wz2100/.update-staging')/x['run']
assert re.fullmatch(r'data130-[a-f0-9]{32}',x['run'])
assert root.parent.resolve()==root.parent and stage.parent.resolve()==stage.parent
root.mkdir(exist_ok=True);stage.mkdir(mode=0o700)
assert root.resolve()==root and stage.resolve()==stage
assert shutil.disk_usage(root).free>x['bytes']+64*1024*1024
missing=[];existing=[]
for e in x['files']:
 assert re.fullmatch('[a-f0-9]{64}',e['sha256'])
 p=root/(e['sha256']+'.data')
 if p.exists():
  assert p.is_file() and not p.is_symlink() and p.stat().st_size==e['bytes']
  assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==e['sha256'];existing.append(e['sha256'])
 else:missing.append(e['sha256'])
print(json.dumps({'stage':str(stage),'missing':missing,'existing':existing,'APKFeedUntouched':True}))
'''
PROMOTE=r'''
from pathlib import Path
import json,sys,hashlib,os,re
x=json.loads(sys.stdin.readline());root=Path('/srv/wz2100/public/downloads/warzone/data-v1');stage=Path(x['stage'])
assert stage.parent==Path('/srv/wz2100/.update-staging') and re.fullmatch(r'data130-[a-f0-9]{32}',stage.name)
assert stage.resolve()==stage and root.resolve()==root
for e in x['files']:
 assert re.fullmatch('[a-f0-9]{64}',e['sha256'])
 target=root/(e['sha256']+'.data');p=target if target.exists() else stage/(e['sha256']+'.data')
 assert p.is_file() and not p.is_symlink() and p.stat().st_size==e['bytes']
 assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==e['sha256']
 if p!=target:os.chmod(p,0o644);os.rename(p,target)
print(json.dumps({'dataPublished':True,'files':len(x['files']),'bytes':sum(e['bytes'] for e in x['files']),'allServerHashesVerified':True,'APKFeedUntouched':True,'stage':str(stage)}))
'''
state=v.remote(SETUP,dict(run=run,**payload));(Q/'data-staging.json').write_text(json.dumps(state,indent=2))
for h in state['missing']:
 p=Q/'payload'/(h+'.data');print('Uploading data',h[:12],p.stat().st_size,flush=True)
 result=subprocess.run(['scp',*v.OPTIONS,str(p),v.HOST+':'+state['stage']+'/'+p.name],capture_output=True)
 if result.returncode:raise RuntimeError('Data transfer failed; prior release/feed unchanged')
record=v.remote(PROMOTE,dict(stage=state['stage'],files=payload['files']));(Q/'data-vps-verified.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
