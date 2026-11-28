"""Commit sanitized publication evidence without changing the developer index."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,subprocess,uuid
ROOT=Path.cwd();Q=ROOT/'work/publication-125'
def git(*args,input=None,env=None):
    return subprocess.run(['git',*args],input=input,env=env,capture_output=True,check=True).stdout
def read(name):return json.loads((Q/name).read_text())
def main():
    github=read('github-live-verified.json');sf=read('sourceforge-verified.json');vps=read('vps-live-verified.json')
    assert github['latest'] and sf['allStoredHashesVerified'] and vps['verified']
    assert read('sf-public-download-verified.json')['verified'] and read('vps-stage-verified.json')['sha256']=='91d5e260f0e152bfb81fd941f53bfd9cc556a6dc27ecccb9f935b4ae9e66c149'
    assert read('sourceforge-page-verified.json')['READMEVisible'] and read('sourceforge-page-verified.json')['APKDefault']
    assert read('final-source-coverage.json')['matching']
    product=read('git-commit.json')['commit']
    record=dict(version='0.99.125',versionCode=95000225,productCommit=product,githubRelease=github['release'],sourceforge=sf['sourceforgeURL'],VPS='https://wz2100.uk/download/',APKBytes=1020060580,APKSHA256='91d5e260f0e152bfb81fd941f53bfd9cc556a6dc27ecccb9f935b4ae9e66c149',sourceBytes=3965561724,sourceSHA256='8af3be159f69e9c5db49885fd3c01a6c1abeda8634398b8ed18cf83e32b96d14',GitHubAssetsVerified=8,SourceForgeStoredFilesVerified=6,READMEVisible=True,APKDefault=True,VPSPreviousVersionPreserved='0.99.119',publicAPKDownloadsVerified=['SourceForge'],VPSStagedHashVerified=True,GooglePlayPublished=False,recordedUTC=datetime.now(timezone.utc).isoformat())
    (Q/'PUBLICATION.json').write_text(json.dumps(record,indent=2)+'\n')
    note='''

## Publication verification — 2026-11-28

All accumulated product changes are committed at `76a80106c6c33cd03334275672ae3167ddfe0e62`; both GitHub `main` and `codex/release-0.99.125` contain that source. The stable [v0.99.125 release](https://github.com/rbabbit/wz-android/releases/tag/v0.99.125) contains eight hash-verified assets, including the exact delivered APK and two complete-source ZIP parts.

The [SourceForge version folder](https://sourceforge.net/projects/warzone2100-andriod/files/0.99.125/) contains the APK, full complete-source ZIP, README change notes, source instructions, verification record and checksums. All six stored files were read back and checked against their original SHA-256 hashes. The page displays README.md and selects the APK as the default download.

The [VPS download page](https://wz2100.uk/download/) links to that SourceForge APK. The public update feed identifies 0.99.125 / 95000225 and retains the canonical VPS APK URL required by the updater. The full public SourceForge APK download and the exact VPS staged APK match the delivered SHA-256. The previous 0.99.119 APK/feed backup was retained and its hash checked. Existing releases, source archives and saved states were preserved. The user curtailed additional verification during publication; no second full public VPS APK download was run.

Publication did not rebuild or change the delivered APK. No additional gameplay or physical-phone coverage is claimed beyond the per-change QA records. Publication evidence and transfer tools are in `work/publication-125/`. No Google Play/AAB or repository visibility change was made.
'''
    doc=ROOT/'docs/releases/0.99.125-published.md';text=doc.read_text()
    if '## Publication verification' not in text:doc.write_text(text.rstrip()+note+'\n')
    heading='''## Published 0.99.125 — 2026-11-28

Exact tested125 is now published under the user’s explicit authorization: all accumulated source on GitHub main/release branch, stable v0.99.125 with eight hash-verified assets, SourceForge full ZIP/APK/README/checksums, VPS 95000225 feed and SourceForge125 download link. See docs/releases/0.99.125-published.md and work/publication-125/PUBLICATION.json. Previous119 APK/feed backup retained; public SourceForge APK, VPS staged APK and all six stored SF file hashes checked. The user curtailed additional publication checks; no second full public VPS APK download was run. No rebuilt APK, new gameplay-test claims, Play/AAB or visibility change. Earlier local-only statements describe their original stages. Future builds still require the user’s exact-build approval.

'''
    git('fetch','origin','refs/heads/main:refs/remotes/origin/main','refs/heads/codex/release-0.99.125:refs/remotes/origin/codex/release-0.99.125')
    parent=git('rev-parse','origin/main').decode().strip();assert parent==product
    assert git('rev-parse','origin/codex/release-0.99.125').decode().strip()==parent
    agent_text=heading+git('show',parent+':AGENTS.md').decode()
    local=ROOT/'AGENTS.md';local.write_text(heading+local.read_text())
    paths={'docs/releases/0.99.125-published.md'}
    for p in Q.iterdir():
        if p.suffix in {'.py','.json','.md'} and p.name not in {'initial-status.json','git-excluded.json','final-github-push.json'}:paths.add(p.relative_to(ROOT).as_posix())
    index_path=git('rev-parse','--git-path','index').decode().strip();index=Path(index_path)
    if not index.is_absolute():index=ROOT/index
    before=hashlib.sha256(index.read_bytes()).hexdigest()
    env=os.environ.copy();env['GIT_INDEX_FILE']=str((Q/('publication-'+uuid.uuid4().hex+'.index')).resolve())
    git('read-tree',parent,env=env)
    git('add','--pathspec-from-file=-','--pathspec-file-nul',input=b'\0'.join(x.encode() for x in sorted(paths))+b'\0',env=env)
    blob=git('hash-object','-w','--stdin',input=agent_text.encode()).decode().strip();git('update-index','--cacheinfo','100644',blob,'AGENTS.md',env=env)
    changed=git('diff','--cached','--name-only',parent,env=env).decode().splitlines()
    assert all(x=='AGENTS.md' or x=='docs/releases/0.99.125-published.md' or x.startswith('work/publication-125/') for x in changed)
    tree=git('write-tree',env=env).decode().strip()
    commit=git('commit-tree',tree,'-p',parent,input=b'Document verified 0.99.125 publication across GitHub, SourceForge and VPS\n\nRetain exact delivery hashes, public download checks, README/default selection, prior-release backup and sanitized publication tooling. No application changes.\n').decode().strip()
    branch='refs/heads/codex/release-0.99.125';git('update-ref',branch,commit,parent)
    git('push','--atomic','origin',commit+':refs/heads/main',branch+':'+branch)
    refs=git('ls-remote','origin','refs/heads/main',branch).decode().splitlines()
    assert len(refs)==2 and all(x.split()[0]==commit for x in refs)
    assert hashlib.sha256(index.read_bytes()).hexdigest()==before
    final=dict(pushed=True,commit=commit,productCommit=product,mainAndReleaseBranchVerified=True,publicationFilesChanged=len(changed),normalIndexUnchanged=True)
    (Q/'final-github-push.json').write_text(json.dumps(final,indent=2));print(json.dumps(final,indent=2))
if __name__=='__main__':main()
