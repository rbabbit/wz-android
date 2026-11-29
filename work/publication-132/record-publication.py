from pathlib import Path
import json,subprocess,hashlib,os,uuid,datetime
R=Path.cwd();Q=R/'work/publication-132'
def read(n):return json.loads((Q/n).read_text())
def git(*args,input=None,env=None):
 p=subprocess.run(['git',*args],input=input,env=env,capture_output=True)
 if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace')[-1800:])
 return p.stdout
GH=read('github-release-published.json');assert GH['latest'] and GH['allAssetSizesAndSHA256Verified']
D=read('DELIVERY.json');A=D['smallAPK'];P=D['playAAB'];S=read('sourceforge-source-uploaded.json');G=read('github-source-verified.json');V=read('public-verified.json');F=read('sourceforge-best-release.json')
assert S['sourceUploaded'] and S['streamSHA256Verified'] and F['is132'] and V['publicWebsiteNewSourceForgeLinkHashSizeVerified']
record={'version':'0.99.132','versionCode':95000232,'APKBytes':A['bytes'],'APK_MB':round(A['bytes']/1e6,2),'APKSHA256':A['sha256'],'directSigningCertificateSHA256':A['certificateSHA256'],'sourceCommit':G['commit'],'GitHubMainVerified':True,'GitHubLatestRelease':GH,'VPSAPKAndFeedPublished':True,'VPSUploadedSHA256Verified':True,'publicVPSRangeAndSizeVerified':True,'SourceForgeAPKUploadedAndRsyncChecksumVerified':True,'SourceForgePublicFileSHA256MetadataVerified':True,'SourceForgeDefault132Verified':True,'websiteLinksExactSourceForge132APK':True,'websiteHashAndMBVerified':True,'completeSourceUploaded':S,'PlayAAB':P,'PlayAABSubmitted':False,'gameplayTestsRun':False,'emulatorUsed':False,'runtimeVerified':False,'oldReleasesAndDataPreserved':True,'external130GameDataUnchanged':True,'recordedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(Q/'PUBLICATION.json').write_text(json.dumps(record,indent=2)+'\n')
notes=(Q/'README.md').read_text()+f"\nPublication completed: website/VPS and SourceForge serve the exact small APK, with matching hash/size; SourceForge default is 0.99.132. Complete source uploaded with stream hash and transfer acknowledgements checked. Full public binary readback was not repeated. GitHub source commit: `{G['commit']}`. Signed full Play AAB: {P['bytes']:,} bytes, SHA-256 `{P['sha256']}`. No Play Console submission or gameplay/emulator tests.\n"
(R/'docs/releases/0.99.132-published.md').write_text(notes)
parent=git('ls-remote','origin','refs/heads/main').decode().split()[0];assert parent==G['commit']
idx=Path(git('rev-parse','--git-path','index').decode().strip());idx=idx if idx.is_absolute() else R/idx;before=hashlib.sha256(idx.read_bytes()).hexdigest()
env=os.environ.copy();env['GIT_INDEX_FILE']=str(Q/('receipts-'+uuid.uuid4().hex+'.index'));git('read-tree',parent,env=env)
names={'docs/releases/0.99.132-published.md'}
for p in Q.iterdir():
 if p.is_file() and p.suffix in {'.py','.json','.md','.txt'} and p.name not in {'service-inspect.json','website-before.json'}:names.add(p.relative_to(R).as_posix())
git('add','-f','--pathspec-from-file=-','--pathspec-file-nul',input=b'\0'.join(n.encode() for n in sorted(names))+b'\0',env=env)
tree=git('write-tree',env=env).decode().strip();commit=git('commit-tree',tree,'-p',parent,input=b'Record 0.99.132 VPS and SourceForge publication and signed Play bundle\n\nVerify remote main source, APK transfer checksums, public website version/size/hash/link, SourceForge default and full Play signing/asset pack. Retain exact prior installer and data files; no gameplay tests or Play Console submission.\n').decode().strip()
git('push','--atomic','origin',commit+':refs/heads/main',commit+':refs/heads/codex/release-0.99.132');remote=git('ls-remote','origin','refs/heads/main').decode().split()[0];assert remote==commit and hashlib.sha256(idx.read_bytes()).hexdigest()==before
(Q/'github-publication-verified.json').write_text(json.dumps({'commit':commit,'remoteMainVerified':remote,'sourceCommit':parent,'normalIndexUnchanged':True,'publishedPaths':len(names)},indent=2));print(json.dumps({'publicationComplete':True,'GitHubCommit':commit,'publicAPKBytes':A['bytes'],'playAAB':P['delivery']}),flush=True)
