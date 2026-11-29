"""Commit the approved129 source through a separate index; do not publish APK/feed."""
from pathlib import Path
import hashlib,json,os,re,subprocess,uuid
R=Path.cwd();Q=R/'work/publication-129';Q.mkdir(exist_ok=True)
def git(*args,input=None,env=None):
 p=subprocess.run(['git',*args],input=input,capture_output=True,env=env)
 if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace')[-1500:])
 return p.stdout
git('fetch','origin','refs/heads/main:refs/remotes/origin/main')
parent=git('rev-parse','origin/main').decode().strip();assert parent=='c14edcf5067c823dc9eb3c2aa9c6e774e057935f'
names={'AGENTS.md','app/build.gradle.kts','README-MULTIPLAYER-LOBBY-FAMILY-0.99.129.md',
 'docs/qa/MULTIPLAYER-LOBBY-FAMILY-0.99.129-2026-11-29.md',
 'app/src/main/assets/multiplayer/lobby-http.js','app/src/main/assets/multiplayer/session.js',
 'app/src/main/assets/multiplayer/warzone2100.js','app/src/main/assets/multiplayer/warzone2100.wasm',
 'app/src/main/java/com/rbabbit/blocknight/warzone/CronetLobbyHttp.java',
 'app/src/main/java/com/rbabbit/blocknight/warzone/FamilyLobbyHttp.java',
 'app/src/main/java/com/rbabbit/blocknight/warzone/MultiplayerActivity.java',
 'app/src/main/assets/legal/android/OKHTTP-LICENSE.txt','app/src/main/assets/legal/android/OKIO-LICENSE.txt',
 'app/src/main/assets/legal/android/LOBBY-FAMILY-129-NOTICES.txt'}
for folder in [R/'vendor/native-129',R/'work/mp-family-129',R/'work/lobby-details-128',Q]:
 for p in folder.rglob('*'):
  if p.is_file() and p.suffix not in {'.apk','.aab','.zip','.idsig','.pyc','.log','.index','.d'} and '__pycache__' not in p.parts and 'configdir' not in p.parts:
   if p.stat().st_size<95*1024**2:names.add(p.relative_to(R).as_posix())
for n in names:
 p=R/n
 if p.stat().st_size<5_000_000:
  assert not re.search(rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9_]{25,}|\bgithub_pat_[A-Za-z0-9_]{35,}',p.read_bytes()),n
originalIndex=Path(git('rev-parse','--git-path','index').decode().strip());originalIndex=originalIndex if originalIndex.is_absolute() else R/originalIndex
indexHash=hashlib.sha256(originalIndex.read_bytes()).hexdigest()
env=os.environ.copy();env['GIT_INDEX_FILE']=str(Q/('source-'+uuid.uuid4().hex+'.index'))
git('read-tree',parent,env=env)
git('add','-f','--pathspec-from-file=-','--pathspec-file-nul',input=b'\0'.join(n.encode() for n in sorted(names) if n!='AGENTS.md')+b'\0',env=env)
remote=git('show',parent+':AGENTS.md').decode();local=(R/'AGENTS.md').read_text();parts=lambda s:re.split(r'(?m)(?=^#{1,2} )',s)
titles={s.splitlines()[0] for s in parts(remote) if s.strip()};memory=''.join(s for s in parts(local) if s.strip() and s.splitlines()[0] not in titles)+remote
blob=git('hash-object','-w','--stdin',input=memory.encode()).decode().strip();git('update-index','--cacheinfo','100644',blob,'AGENTS.md',env=env)
tree=git('write-tree',env=env).decode().strip()
commit=git('commit-tree',tree,'-p',parent,input=b'Fix Android multiplayer empty lobby details and preserve HTTP errors\n\nUser approved the exact0.99.129 APK. Retain Cronet primary and128 TCP acknowledgement; add bounded network-scoped family fallback with fresh signed requests. Exact Wave, Wi-Fi/emulated mobile and controlled cancellation/denial checks recorded. New small-installer packaging is a separate follow-up.\n').decode().strip()
branch='refs/heads/codex/release-0.99.129';git('update-ref',branch,commit,'0'*40)
git('push','--atomic','origin',commit+':refs/heads/main',branch+':'+branch)
remoteSHA=git('ls-remote','origin','refs/heads/main').decode().split()[0];assert remoteSHA==commit
assert hashlib.sha256(originalIndex.read_bytes()).hexdigest()==indexHash
record={'pushed':True,'commit':commit,'parent':parent,'mainVerifiedByLsRemote':remoteSHA,'normalIndexUnchanged':True,'sourcePaths':len(names),'apkPublished':False,'feedChanged':False}
(Q/'github-source-verified.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2),flush=True)
