"""Commit all current product changes with a separate index; retain the checkout."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,re,subprocess,uuid
R=Path.cwd();Q=R/'work/publication-128'
def git(*args,input=None,env=None):return subprocess.run(['git',*args],input=input,capture_output=True,check=True,env=env).stdout
git('fetch','origin','refs/heads/main:refs/remotes/origin/main')
parent=git('rev-parse','origin/main').decode().strip();assert parent=='c1ba784d1b4a540301723e48a84e240714c8aa0e'
paths=set(json.loads((R/'work/publication-125/git-paths.json').read_text()))
paths.update(p.relative_to(R).as_posix() for p in R.glob('*.md'))
paths.update(p.relative_to(R).as_posix() for p in (R/'tools').glob('*.py'))
for group in ['work/play-126','work/play-128','work/mp-ipv6-127','work/mp-connect-128','work/publication-128','vendor/native-128']:
 for p in (R/group).rglob('*'):
  if p.is_file():paths.add(p.relative_to(R).as_posix())
for p in (R/'docs').rglob('*.md'):paths.add(p.relative_to(R).as_posix())
selected=[]
for p in sorted(paths):
 f=R/p;low=p.lower()
 if not f.is_file():continue
 if any(t in low for t in ['/classes/','/model-classes/','/dex/','browser-profile','userdata','configdir/','node_modules/']):continue
 if f.suffix.lower() in {'.apk','.aab','.apks','.idsig','.zip','.index','.img','.qcow2','.class','.dex','.keystore','.jks','.log','.d'}:continue
 if f.stat().st_size>95*1024*1024:continue
 if f.stat().st_size<5_000_000:
  data=f.read_bytes()
  assert not re.search(rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9_]{25,}|\bgithub_pat_[A-Za-z0-9_]{35,}',data),p
 selected.append(p)
# Merge remotely retained memory rather than replacing it with this old checkout.
remote=git('show',parent+':AGENTS.md').decode();local=(R/'AGENTS.md').read_text();split=lambda s:re.split(r'(?m)(?=^#{1,2} )',s)
titles={s.splitlines()[0] for s in split(remote) if s.strip()};new=[s for s in split(local) if s.strip() and s.splitlines()[0] not in titles];agents=''.join(new)+remote
indexpath=Path(git('rev-parse','--git-path','index').decode().strip());indexpath=indexpath if indexpath.is_absolute() else R/indexpath;normalhash=hashlib.sha256(indexpath.read_bytes()).hexdigest()
env=os.environ.copy();env['GIT_INDEX_FILE']=str((Q/('release-'+uuid.uuid4().hex+'.index')).resolve());git('read-tree',parent,env=env)
git('add','-f','--pathspec-from-file=-','--pathspec-file-nul',input=b'\0'.join(p.encode() for p in selected if p!='AGENTS.md')+b'\0',env=env)
blob=git('hash-object','-w','--stdin',input=agents.encode()).decode().strip();git('update-index','--cacheinfo','100644',blob,'AGENTS.md',env=env)
changed=git('diff','--cached','--name-only',parent,env=env).decode().splitlines();tree=git('write-tree',env=env).decode().strip()
commit=git('commit-tree',tree,'-p',parent,input=b'Release Warzone 2100 Android 0.99.128\n\nPublish user-approved IPv6 support, IPv6-only room eligibility and native TCP connection-result/fallback correction. Retain all current source, Play Asset Delivery build support and prior releases. User confirmed128 works and requested publication with no additional tests.\n').decode().strip()
branch='refs/heads/codex/release-0.99.128';git('update-ref',branch,commit,'0'*40)
git('push','--atomic','origin',commit+':refs/heads/main',branch+':'+branch)
assert hashlib.sha256(indexpath.read_bytes()).hexdigest()==normalhash
record=dict(pushed=True,commit=commit,parent=parent,branch=branch,changedFiles=len(changed),normalIndexUnchanged=True,noTestsRun=True,recordedUTC=datetime.now(timezone.utc).isoformat());(Q/'git-commit.json').write_text(json.dumps(record,indent=2));(Q/'github-source-pushed.json').write_text(json.dumps(record,indent=2));(Q/'git-paths.json').write_text(json.dumps(selected,indent=2));print(json.dumps(record,indent=2),flush=True)
