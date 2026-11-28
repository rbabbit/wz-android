from pathlib import Path
import subprocess,json,os,re,hashlib
r=Path.cwd();q=r/'work/publication-119';parent='refs/remotes/origin/codex/release-0.99.94';branch='refs/heads/codex/release-0.99.119'
def git(*args,input=None,env=None):return subprocess.run(['git',*args],input=input,capture_output=True,check=True,env=env).stdout
parent_sha=git('rev-parse',parent).decode().strip()
remote_changed=set(git('diff','--name-only','HEAD',parent).decode().splitlines())
paths=json.loads((q/'git-paths.json').read_text());paths=[p for p in paths if p not in remote_changed or p=='AGENTS.md']
# Retain fuller remote memory sections, then add local sections that are new.
local=(r/'AGENTS.md').read_text();remote=git('show',parent+':AGENTS.md').decode()
def sections(s):return re.split(r'(?m)(?=^#{1,2} )',s)
remote_sections=sections(remote);local_sections=sections(local)
titles={s.splitlines()[0] for s in remote_sections if s.strip()}
new=[s for s in local_sections if s.strip() and s.splitlines()[0] not in titles]
authorization='''## Authorized 0.99.119 publication — 2026-11-27

After delivery of the exact 0.99.119 APK and source, the user explicitly requested all changes and latest APK on GitHub, VPS version/APK publication, and SourceForge. This supersedes earlier local-only/documentation-only restrictions for that exact delivered build and accumulated source. Preserve older releases and backups; no Google Play/AAB publication was requested. Existing per-change test limits remain factual; publication adds no gameplay testing.

'''
merged=authorization+''.join(new)+remote
(q/'AGENTS-published.md').write_text(merged,encoding='utf-8')
notes=r/'docs/releases/0.99.119-published.md';notes.write_bytes((q/'release-notes.md').read_bytes());paths.append(notes.relative_to(r).as_posix())
env=os.environ.copy();index=(q/'release.index').resolve();assert not index.exists();env['GIT_INDEX_FILE']=str(index)
git('read-tree',parent,env=env)
stage=[p for p in paths if p!='AGENTS.md'];git('add','--pathspec-from-file=-','--pathspec-file-nul',input=b'\0'.join(p.encode() for p in stage)+b'\0',env=env)
blob=git('hash-object','-w','--stdin',input=merged.encode()).decode().strip();git('update-index','--cacheinfo','100644',blob,'AGENTS.md',env=env)
names=git('diff','--cached','--name-only',parent,env=env).decode().splitlines()
assert not any(any(x in n.lower() for x in ['browser-profile','temporary-userdata','.keystore','.jks']) for n in names)
tree=git('write-tree',env=env).decode().strip()
commit=git('commit-tree',tree,'-p',parent_sha,input=b'Release Warzone 2100 Android 0.99.119\n\nPreserve all source and curated development evidence since 0.99.94, including the exact delivered Rewards artwork and footer feedback. Retain remote QA memory. Publication explicitly authorized; no new gameplay tests.\n').decode().strip()
git('update-ref',branch,commit,'0'*40)
record=dict(branch=branch,commit=commit,parent=parent_sha,changedFiles=len(names),existingGitHubQANotesPreserved=True,normalWorkingIndexUntouched=True,sourceBlobCount=len(paths))
(q/'git-commit.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2),flush=True)
