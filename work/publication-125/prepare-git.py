from pathlib import Path
import subprocess,json,os,re,hashlib
r=Path.cwd();q=r/'work/publication-125';parent='refs/remotes/origin/codex/release-0.99.119';branch='refs/heads/codex/release-0.99.125'
def git(*a,input=None,env=None):return subprocess.run(['git',*a],input=input,capture_output=True,check=True,env=env).stdout
paths=set(json.loads((q/'git-paths.json').read_text()));paths.add('docs/releases/0.99.125-published.md')
for p in q.iterdir():
 if p.suffix in {'.py','.json','.md'} and p.name not in ['initial-status.json','git-excluded.json','release.index']:paths.add(p.relative_to(r).as_posix())
remote_only=git('diff','--name-only','v0.99.119',parent).decode().splitlines();paths.difference_update(remote_only)
local=(r/'AGENTS.md').read_text();remote=git('show',parent+':AGENTS.md').decode()
def sections(s):return re.split(r'(?m)(?=^#{1,2} )',s)
titles={s.splitlines()[0] for s in sections(remote) if s.strip()};new=[s for s in sections(local) if s.strip() and s.splitlines()[0] not in titles];merged=''.join(new)+remote;(q/'AGENTS-published.md').write_text(merged)
env=os.environ.copy();index=(q/'release.index').resolve();assert not index.exists();env['GIT_INDEX_FILE']=str(index);git('read-tree',parent,env=env)
stage=sorted(paths-{'AGENTS.md'});git('add','--pathspec-from-file=-','--pathspec-file-nul',input=b'\0'.join(p.encode() for p in stage)+b'\0',env=env)
blob=git('hash-object','-w','--stdin',input=merged.encode()).decode().strip();git('update-index','--cacheinfo','100644',blob,'AGENTS.md',env=env)
changed=git('diff','--cached','--name-only',parent,env=env).decode().splitlines();assert not any(any(t in p.lower() for t in ['browser-profile','userdata','.keystore','.jks']) for p in changed)
tree=git('write-tree',env=env).decode().strip();sha=git('commit-tree',tree,'-p',git('rev-parse',parent).decode().strip(),input=b'Release Warzone 2100 Android 0.99.125\n\nPublish all accumulated source changes, including Maze/Crystal corrections, home settings, multiplayer waiting-room/Quick Chat, browser refresh/filter fixes, shared MP wheel and Slots-only picker. Preserve prior source and QA documentation. Exact125 publication explicitly authorized; no new gameplay changes or Play release.\n').decode().strip();git('update-ref',branch,sha,'0'*40)
# Verify every selected source blob, not just that a commit was created.
verified=0
for p in stage:
 expected=git('hash-object','--',p).decode().strip();actual=git('rev-parse',sha+':'+p).decode().strip();assert actual==expected,p;verified+=1
for p in remote_only:assert git('rev-parse',sha+':'+p)==git('rev-parse',parent+':'+p)
assert subprocess.run(['git','merge-base','--is-ancestor','origin/main',sha]).returncode==0
record={'branch':branch,'commit':sha,'parent':git('rev-parse',parent).decode().strip(),'previousMain':git('rev-parse','origin/main').decode().strip(),'changedFiles':len(changed),'verifiedSourceFiles':verified,'remoteDocumentationPreserved':remote_only,'normalWorkingIndexUntouched':True};(q/'git-commit.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2),flush=True)
print('Pushing main and release branch atomically without force',flush=True)
print(git('push','--atomic','origin',sha+':refs/heads/main',branch+':'+branch).decode(),flush=True)
refs=git('ls-remote','origin','refs/heads/main',branch).decode();assert all(line.split()[0]==sha for line in refs.splitlines()) and len(refs.splitlines())==2
(q/'github-source-pushed.json').write_text(json.dumps({**record,'remoteHeadsVerified':True,'refs':refs},indent=2));print('GitHub main and release branch both verified at '+sha,flush=True)
