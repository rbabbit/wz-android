from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,os,uuid,hashlib,re
R=Path.cwd();Q=R/'work/publication-130'
def read(n):return json.loads((Q/n).read_text())
def git(*args,input=None,env=None):
 p=subprocess.run(['git',*args],input=input,env=env,capture_output=True)
 if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace')[-1500:])
 return p.stdout
vps=read('vps-public-verified.json');sf=read('sourceforge-files-uploaded.json');default=read('sourceforge-default.json');link=read('vps-sourceforge-link.json');source=read('sourceforge-source-uploaded.json');cleanup=read('root-cleanup.json')
assert vps['feedVerified'] and sf['rsyncChecksumsVerified'] and default['defaultAPK130Verified'] and link['pageReferences130'] and source['streamSHA256Verified']
record={'version':'0.99.130','versionCode':95000230,'APKBytes':287381144,'APKSHA256':vps['publicHTTPSHA256'],'userApprovedExactSmallAPK':True,'VPSAPKFeedPublicHashVerified':True,'SourceForgeAPKPublicHashVerified':True,'SourceForgeDefaultAPKVerified':True,'VPSPageLinksSourceForge130':True,'completeSourceUploaded':source,'gameDataPublishedAndPreviouslyVerified':True,'startupGameDataBytes':696961614,'fullGooglePlayBundleAlreadyDelivered':True,'GooglePlayConsolePublished':False,'rebuiltAPK':False,'newGameplayTestsRun':False,'rootCleanup':cleanup,'oldLocalAndSourceForgeReleasesPreserved':True,'oldVPSRootBackupsDeletedByExplicitUserRequest':True,'recordedUTC':datetime.now(timezone.utc).isoformat()}
(Q/'PUBLICATION.json').write_text(json.dumps(record,indent=2)+'\n')
doc='''# 0.99.130 published — 2026-11-29

The user confirmed the exact small APK downloaded its game data successfully and authorized VPS/SourceForge publication. The unchanged 287,381,144-byte signed APK is now the canonical VPS installer and SourceForge default. SHA-256: `6c85fbb7396224393a23090585d768b9a008abb3688e4546643646601b193c40`.

The VPS feed identifies versionCode95000230, version0.99.130 and that exact length/hash. Its download page links to the130 SourceForge APK. Both public APK downloads passed full byte/hash readback; SourceForge default metadata and the public website link were verified. README and checksums are published. The matching 4,182,222,492-byte complete source ZIP was streamed to SourceForge with hash and transfer acknowledgements checked. No full4 GB source readback was performed.

The nine game-data payloads total696,961,614 bytes. They remain on VPS and SourceForge and were verified before this publication. The full signed Google Play AAB remains the separately delivered install-time Play Asset Delivery bundle; no Play Console submission occurred.

During publication, copying the old VPS APK backup exhausted disk space before the canonical installer changed. Only that attempt's incomplete copy was removed; a hard link then preserved the previous APK through the atomic replacement. Subsequently, the user explicitly requested deletion of every non-hidden item under `/root`. That cleanup removed old VPS backups/staging material and freed15,998,648,320 bytes. Hidden entries, including `.ssh`, were preserved. The empty runtime publication lock was recreated so the existing mirror service continues working. Live files under `/srv` and older local/SourceForge releases were retained.

No APK was rebuilt, and no additional gameplay or emulator tests were run during publication. The exact APK's earlier checks and the user's phone confirmation remain the acceptance evidence. Publication receipts are in `work/publication-130/PUBLICATION.json`.
'''
path=R/'docs/releases/0.99.130-published.md';path.parent.mkdir(parents=True,exist_ok=True);path.write_text(doc)
git('fetch','origin','refs/heads/main:refs/remotes/origin/main');parent=git('rev-parse','origin/main').decode().strip()
assert git('merge-base','--is-ancestor','6d374db04cd150aa5b9e06c246d886fc8a83258f',parent)==b''
README=git('show',parent+':README.md').decode().replace('The new APK/update feed is awaiting exact-build user approval; GitHub source publication does not mean that installer has been deployed.','The user approved the exact small APK after its startup data download worked on their phone. The 287 MB installer, update feed and SourceForge default are now published; see docs/releases/0.99.130-published.md.')
heading='''## Published small 0.99.130 — 2026-11-29

Exact small130 APK approved after user phone data-download test, then published unchanged to VPS and SourceForge. Canonical feed95000230 and public APK SHA2566c85fbb7... verified, SF default287 MB and website130 link verified; complete source, README/checksums published. Full Play AAB remains locally delivered, no Play upload. User then expressly authorized clearing all non-hidden /root contents; old VPS root backups removed,16 GB freed, hidden data preserved. Empty mirror runtime lock recreated; live /srv files and old local/SF releases retained. No rebuild or new gameplay testing during publication. See docs/releases/0.99.130-published.md and work/publication-130/PUBLICATION.json. Historical pending-publication statements describe their original stage. Future APKs still require exact-build user approval.

'''
agents=heading+git('show',parent+':AGENTS.md').decode()
paths={'docs/releases/0.99.130-published.md'}
for p in Q.iterdir():
 if p.suffix in {'.py','.json','.md','.txt'} and p.name!='publication-github-verified.json':paths.add(p.relative_to(R).as_posix())
for name in paths:
 b=(R/name).read_bytes();assert not re.search(rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9_]{25,}|\bgithub_pat_[A-Za-z0-9_]{35,}',b),name
index=Path(git('rev-parse','--git-path','index').decode().strip());index=index if index.is_absolute() else R/index;before=hashlib.sha256(index.read_bytes()).hexdigest()
env=os.environ.copy();env['GIT_INDEX_FILE']=str(Q/('published-'+uuid.uuid4().hex+'.index'));git('read-tree',parent,env=env)
git('add','-f','--pathspec-from-file=-','--pathspec-file-nul',input=b'\0'.join(p.encode() for p in sorted(paths))+b'\0',env=env)
for name,data in [('README.md',README),('AGENTS.md',agents)]:
 blob=git('hash-object','-w','--stdin',input=data.encode()).decode().strip();git('update-index','--cacheinfo','100644',blob,name,env=env)
tree=git('write-tree',env=env).decode().strip();commit=git('commit-tree',tree,'-p',parent,input=b'Record approved small130 APK publication and VPS storage cleanup\n\nVerify exact APK hashes, update feed, SourceForge default and download-page mirror link. Retain matching source and publication evidence; record explicit non-hidden root cleanup. No product changes or new gameplay tests.\n').decode().strip()
git('push','--atomic','origin',commit+':refs/heads/main',commit+':refs/heads/codex/release-0.99.130')
refs=git('ls-remote','origin','refs/heads/main','refs/heads/codex/release-0.99.130').decode().splitlines();assert len(refs)==2 and all(x.split()[0]==commit for x in refs);assert hashlib.sha256(index.read_bytes()).hexdigest()==before
localAgents=R/'AGENTS.md'
if not localAgents.read_text().startswith('## Published small 0.99.130'):localAgents.write_text(heading+localAgents.read_text())
out={'commit':commit,'mainAndReleaseBranchVerified':True,'normalIndexUnchanged':True,'productSourceCommit':'6d374db04cd150aa5b9e06c246d886fc8a83258f'};(Q/'publication-github-verified.json').write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
