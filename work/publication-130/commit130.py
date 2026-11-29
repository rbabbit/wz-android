"""Push completed130 source, retaining checkout/index and the APK publication gate."""
from pathlib import Path
import subprocess,hashlib,json,os,re,uuid,shutil
R=Path.cwd();Q=R/'work/publication-130'
def git(*args,input=None,env=None):
 p=subprocess.run(['git',*args],input=input,capture_output=True,env=env)
 if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace')[-2000:])
 return p.stdout
git('fetch','origin','refs/heads/main:refs/remotes/origin/main');parent=git('rev-parse','origin/main').decode().strip()
assert parent=='4a66d33f2b0a9974def50a843e9ee28eb8eab398'
doc='docs/qa/SMALL-APK-0.99.130-2026-11-29.md';shutil.copy2(R/'README-SMALL-APK-0.99.130.md',R/doc)
readme=git('show',parent+':README.md').decode();section='''
## Source update: 0.99.130

The direct installer is now287 MB, with a verified/resumable665 MiB startup data download. The full Google Play AAB retains all assets in its base/install-time PAD pack and never uses that downloader. The approved129 multiplayer fixes are retained; Home artwork/layout is unchanged.

The exact small APK passed first-run/resume/integrity/offline loading and real Arc Wave room checks. Data-only files are mirrored on VPS and SourceForge. The new APK/update feed is awaiting exact-build user approval; GitHub source publication does not mean that installer has been deployed.

See [130 changes and verification](README-SMALL-APK-0.99.130.md) and [129 multiplayer fix](README-MULTIPLAYER-LOBBY-FAMILY-0.99.129.md). Use `tools/build-normal-apk.py --small` for the direct channel and `tools/build-play-release.py` for the usual full Play bundle.

'''
lines=readme.splitlines(keepends=True);position=next((i+1 for i,s in enumerate(lines) if s.startswith('# ')),0);lines.insert(position,section);(R/'README.md').write_text(''.join(lines))
names={'README.md','AGENTS.md','README-SMALL-APK-0.99.130.md',doc,'app/build.gradle.kts','app/src/main/assets/direct-game-data.json',
 'tools/build-normal-apk.py','tools/build-play-release.py','tools/prepare-direct-data.py'}
for f in ['DirectGameData','DirectDataBootstrap','GameAssets','MainActivity','MultiplayerActivity','MusicPackStore']:
 names.add('app/src/main/java/com/rbabbit/blocknight/warzone/'+f+'.java')
for folder in [R/'work/direct-data-130',Q]:
 for p in folder.rglob('*'):
  if p.is_file() and not any(x in p.parts for x in ['payload','classes','dex','__pycache__']) and p.suffix not in {'.apk','.aab','.apks','.jks','.keystore','.zip','.idsig','.log','.pyc','.class','.dex','.index'}:
   if p.stat().st_size<95*1024**2:names.add(p.relative_to(R).as_posix())
for n in names:
 p=R/n
 if p.stat().st_size<5_000_000:
  assert not re.search(rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9_]{25,}|\bgithub_pat_[A-Za-z0-9_]{35,}',p.read_bytes()),n
index=Path(git('rev-parse','--git-path','index').decode().strip());index=index if index.is_absolute() else R/index
before=hashlib.sha256(index.read_bytes()).hexdigest();env=os.environ.copy();env['GIT_INDEX_FILE']=str(Q/('source-'+uuid.uuid4().hex+'.index'))
git('read-tree',parent,env=env);git('add','-f','--pathspec-from-file=-','--pathspec-file-nul',input=b'\0'.join(n.encode() for n in sorted(names) if n!='AGENTS.md')+b'\0',env=env)
remote=git('show',parent+':AGENTS.md').decode();local=(R/'AGENTS.md').read_text();split=lambda s:re.split(r'(?m)(?=^#{1,2} )',s)
titles={s.splitlines()[0] for s in split(remote) if s.strip()};memory=''.join(s for s in split(local) if s.strip() and s.splitlines()[0] not in titles)+remote
blob=git('hash-object','-w','--stdin',input=memory.encode()).decode().strip();git('update-index','--cacheinfo','100644',blob,'AGENTS.md',env=env)
tree=git('write-tree',env=env).decode().strip();commit=git('commit-tree',tree,'-p',parent,input=b'Add small direct APK with resumable verified game-data setup\n\nKeep the full Google Play install-time asset pack. Preserve direct upgrade signing and129 multiplayer fixes. Exact130 small APK startup, interruption/resume, cache repair, offline loading and Arc Wave acceptance verified. Installer/feed publication awaits exact-build user approval.\n').decode().strip()
branch='refs/heads/codex/release-0.99.130';git('update-ref',branch,commit,'0'*40);git('push','--atomic','origin',commit+':refs/heads/main',branch+':'+branch)
remoteSHA=git('ls-remote','origin','refs/heads/main').decode().split()[0];assert remoteSHA==commit
for n in names:
 if n!='AGENTS.md':assert git('rev-parse',commit+':'+n).decode().strip()==git('hash-object',str(R/n)).decode().strip(),n
assert hashlib.sha256(index.read_bytes()).hexdigest()==before
record={'sourcePublished':True,'commit':commit,'parent':parent,'remoteMainVerified':remoteSHA,'sourcePaths':len(names),'allSelectedSourceBlobsMatch':True,'originalIndexUnchanged':True,'APKPublished':False,'feedChanged':False}
(Q/'github-source-verified.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2),flush=True)
