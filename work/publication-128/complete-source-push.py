from pathlib import Path
from datetime import datetime,timezone
import subprocess,os,hashlib,json,uuid,importlib.util
r=Path.cwd();q=r/'work/publication-128'
def git(*a,input=None,env=None):return subprocess.run(['git',*a],input=input,env=env,capture_output=True,check=True).stdout
parent='c5e342ce0a68271753d389973c48701678afb3ca'
git('fetch','origin','refs/heads/main:refs/remotes/origin/main');assert git('rev-parse','origin/main').decode().strip()==parent
index=Path(git('rev-parse','--git-path','index').decode().strip());index=index if index.is_absolute() else r/index;before=hashlib.sha256(index.read_bytes()).hexdigest()
env=os.environ.copy();env['GIT_INDEX_FILE']=str(q/('bridge-'+uuid.uuid4().hex+'.index'));git('read-tree',parent,env=env)
git('add','-f','--','app/src/main/assets/multiplayer/socket-bridge.js',env=env)
tree=git('write-tree',env=env).decode().strip();commit=git('commit-tree',tree,'-p',parent,input=b'Include IPv6 host normalization in retained socket bridge\n\nPublish the existing tested socket-bridge source matching the approved128 delivery. No application rebuild or additional testing.\n').decode().strip()
branch='refs/heads/codex/release-0.99.128';git('update-ref',branch,commit,parent);git('push','--atomic','origin',commit+':refs/heads/main',branch+':'+branch)
assert hashlib.sha256(index.read_bytes()).hexdigest()==before
record={'pushed':True,'commit':commit,'parent':parent,'normalIndexUnchanged':True,'noTestsRun':True,'recordedUTC':datetime.now(timezone.utc).isoformat()};(q/'github-source-complete.json').write_text(json.dumps(record,indent=2))
spec=importlib.util.spec_from_file_location('g',r/'archive/v0.95-test/release-tools/publish-release.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);g.CREDENTIAL_CWD=r
draft=json.loads((q/'github-draft.json').read_text());rel=g.api('GET',g.REPO+'/releases/'+str(draft['id']));assert rel['draft'];assert g.api('GET',g.REPO+'/git/ref/tags/v0.99.128',missing=True) is None
rel=g.api('PATCH',g.REPO+'/releases/'+str(rel['id']),{'target_commitish':commit});assert rel['target_commitish']==commit
(q/'github-target-updated.json').write_text(json.dumps({'draftReleaseID':rel['id'],'sourceCommit':commit,'tagDidNotExist':True},indent=2));print(json.dumps(record,indent=2))
