"""Record the authorized publication and push receipts without modifying the normal index."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,importlib.util,json,os,re,subprocess,uuid
R=Path.cwd();Q=R/'work/publication-128'
def git(*a,input=None,env=None):return subprocess.run(['git',*a],input=input,env=env,capture_output=True,check=True).stdout
def read(n):return json.loads((Q/n).read_text())
def main():
 product=read('github-source-complete.json')['commit'];sf=read('sourceforge-published.json');vps=read('vps-deployment.json');link=read('vps-sourceforge-link.json');aab=json.loads((R/'work/play-128/BUILD.json').read_text())
 assert sf['published'] and sf['transferHashVerified'] and vps['published'] and not vps['testsRun'] and link['pageReferences128']
 s=importlib.util.spec_from_file_location('g',R/'archive/v0.95-test/release-tools/publish-release.py');g=importlib.util.module_from_spec(s);s.loader.exec_module(g);g.CREDENTIAL_CWD=R
 release=g.api('GET',g.REPO+'/releases/tags/v0.99.128');assert not release['draft'] and release['target_commitish']==product
 assert g.api('GET',g.REPO+'/git/ref/tags/v0.99.128')['object']['sha']==product
 assets=g.check_assets(g.assets_for(release),read('assets.json'),complete=True)
 github=read('github-published.json');github.update(commit=product,assets=[g.asset_metadata(a) for a in assets.values()]);(Q/'github-published.json').write_text(json.dumps(github,indent=2))
 record=dict(version='0.99.128',versionCode=95000228,sourceCommit=product,githubRelease=release['html_url'],githubAssets=10,SourceForgeFiles=6,sourceforge=sf['sourceforgeURL'],VPS='https://wz2100.uk/download/',APKBytes=vps['actualBytes'],APKSHA256=vps['actualSHA256'],sourceBytes=4040073868,sourceSHA256='b6eb982adc96c1b450cf1e83153620ce9f2b4d37269825978fd0943beb5374be',AAB=aab['deliveryAAB'],AABSHA256=aab['sha256'],PlayAssetDelivery='warzone_data / install-time',liveAds=True,GooglePlayConsolePublished=False,additionalTestingRun=False,userConfirmedExactAPKWorks=True,previousReleasePreserved=vps['previousVersion'],READMEVisible=True,APKDefault=True,VPSSourceForgeLinkUpdated=True,recordedUTC=datetime.now(timezone.utc).isoformat())
 (Q/'PUBLICATION.json').write_text(json.dumps(record,indent=2)+'\n')
 doc=R/'docs/releases/0.99.128-published.md';note='''

## Publication completed — 2026-11-28

All current source, including IPv6 host normalization in the retained socket bridge, is published on GitHub main and codex/release-0.99.128. Product source is at `5ed8031345b51c9f4dba24a2f0452f4df65ef84a`; the v0.99.128 release tag points to that commit. The stable GitHub release contains ten assets: the unchanged approved APK, signed Play AAB, three complete-source parts, change README, source instructions, join script, historical verification record and checksums.

SourceForge contains the full 4,040,073,868-byte matching source ZIP, unchanged APK, README, source instructions, historical verification and checksums. The source was streamed through the VPS without retaining signed URLs or GitHub credentials; transfer-time hashes and SCP acknowledgements were checked. No additional full stored-file readback was run. SourceForge displays README.md and selects128 APK as its default download.

The VPS update feed now identifies0.99.128 /95000228 with the approved APK hash and canonical updater URL. Its download page links to the128 SourceForge APK. Previous125 APK/feed backups, existing releases and saved states were preserved.

The signed publisher AAB is delivered in Downloads with install-time warzone_data Play Asset Delivery and live ads. No Google Play Console submission or repository visibility change was made. The user confirmed that128 works and explicitly requested no further tests; no new emulator, gameplay or bundle tests were run during publication. Existing historical per-change coverage limits remain documented.
'''
 if '## Publication completed' not in doc.read_text():doc.write_text(doc.read_text().rstrip()+note+'\n')
 heading='''## Published 0.99.128 — 2026-11-28

User confirmed exact128 works and authorized GitHub/VPS/SourceForge publication plus signed Play AAB with NO further tests. All current product source is on main/release128; stable v0.99.128 targets5ed8031 and contains ten assets. SourceForge has full ZIP/APK/README/checksums and default128 APK. VPS95000228 hash/feed and SourceForge128 website link are live;125 APK/feed backup retained. Play AAB128 is locally delivered with live ads and install-time warzone_data PAD, no Play Console upload. Publication uses transfer hashes/receipts, not new gameplay/bundle tests. See docs/releases/0.99.128-published.md and work/publication-128/PUBLICATION.json. Earlier local-only statements describe their original stages; future APK builds still require exact-build user approval.

'''
 git('fetch','origin','refs/heads/main:refs/remotes/origin/main');parent=git('rev-parse','origin/main').decode().strip();assert parent==product
 agents=heading+git('show',parent+':AGENTS.md').decode();local=R/'AGENTS.md'
 if not local.read_text().startswith('## Published 0.99.128'):local.write_text(heading+local.read_text())
 paths={'docs/releases/0.99.128-published.md','work/play-128/BUILD.json','work/play-128/build128.py'}
 for p in Q.iterdir():
  if p.suffix in {'.py','.json','.md'} and p.name!='final-github-push.json':paths.add(p.relative_to(R).as_posix())
 for p in paths:
  data=(R/p).read_bytes();assert not re.search(rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9_]{25,}|\bgithub_pat_[A-Za-z0-9_]{35,}|https://release-assets\.githubusercontent\.com/[^\s"\']+\?',data),p
 index=Path(git('rev-parse','--git-path','index').decode().strip());index=index if index.is_absolute() else R/index;before=hashlib.sha256(index.read_bytes()).hexdigest()
 env=os.environ.copy();env['GIT_INDEX_FILE']=str(Q/('publication-'+uuid.uuid4().hex+'.index'));git('read-tree',parent,env=env)
 git('add','-f','--pathspec-from-file=-','--pathspec-file-nul',input=b'\0'.join(x.encode() for x in sorted(paths))+b'\0',env=env)
 blob=git('hash-object','-w','--stdin',input=agents.encode()).decode().strip();git('update-index','--cacheinfo','100644',blob,'AGENTS.md',env=env)
 tree=git('write-tree',env=env).decode().strip();commit=git('commit-tree',tree,'-p',parent,input=b'Document 0.99.128 GitHub, VPS, SourceForge and Play bundle delivery\n\nRetain approved build hashes, publication receipts and prior releases. User requested no additional tests. No application changes or Play Console submission.\n').decode().strip()
 branch='refs/heads/codex/release-0.99.128';git('update-ref',branch,commit,parent);git('push','--atomic','origin',commit+':refs/heads/main',branch+':'+branch)
 refs=git('ls-remote','origin','refs/heads/main',branch).decode().splitlines();assert len(refs)==2 and all(x.split()[0]==commit for x in refs);assert hashlib.sha256(index.read_bytes()).hexdigest()==before
 final=dict(pushed=True,commit=commit,sourceCommit=product,mainAndReleaseBranchPushed=True,normalIndexUnchanged=True,additionalTestsRun=False);(Q/'final-github-push.json').write_text(json.dumps(final,indent=2));print(json.dumps(final,indent=2))
if __name__=='__main__':main()
