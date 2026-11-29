from pathlib import Path
import subprocess,hashlib,json,os,uuid,shutil,urllib.request
R=Path.cwd();Q=R/'work/publication-130';D=R/'work/direct-data-130';out=Path('C:/timerApp/releases/0.99.130-local')
delivery=json.loads((D/'DELIVERY.json').read_text());shutil.copy2(R/'README-SMALL-APK-0.99.130.md',out/'README.md');shutil.copy2(D/'VERIFICATION.json',out/'VERIFICATION.json')
sums=[]
for p in sorted(out.iterdir()):
 if p.is_file() and p.suffix in {'.apk','.aab','.zip','.md','.json'}:
  with p.open('rb') as f:sums.append(hashlib.file_digest(f,'sha256').hexdigest()+'  '+p.name)
(out/'SHA256SUMS.txt').write_text('\n'.join(sums)+'\n')
best=json.load(urllib.request.urlopen('https://sourceforge.net/projects/warzone2100-andriod/best_release.json',timeout=20))
assert best['release']['filename']=='/0.99.128/Warzone-2100-Android-0.99.128.apk';(Q/'sourceforge-default-unchanged.json').write_text(json.dumps({'filename':best['release']['filename'],'sha256':best['release']['sha256sum'],'unchanged':True},indent=2))
(Q/'release-package.json').write_text(json.dumps({'directory':str(out),'APKBytes':delivery['smallAPK']['bytes'],'APK_SHA256':delivery['smallAPK']['sha256'],'fullPlayAABBytes':delivery['playAAB']['bytes'],'completeSourceSHA256':delivery['completeSourceSHA256'],'READMEPrepared':True,'hashListPrepared':True,'dataVPSAndSourceForgeMirrored':True,'APKFeedAndDefaultInstallerUnchanged':True,'requiresExact130UserApproval':True},indent=2))
def git(*args,input=None,env=None):return subprocess.run(['git',*args],input=input,env=env,capture_output=True,check=True).stdout
parent=git('ls-remote','origin','refs/heads/main').decode().split()[0];assert parent=='6d374db04cd150aa5b9e06c246d886fc8a83258f'
index=Path(git('rev-parse','--git-path','index').decode().strip());index=index if index.is_absolute() else R/index;indexHash=hashlib.sha256(index.read_bytes()).hexdigest()
env=os.environ.copy();env['GIT_INDEX_FILE']=str(Q/('receipts-'+uuid.uuid4().hex+'.index'));git('read-tree',parent,env=env)
names=['work/direct-data-130/package-source.py','work/direct-data-130/DELIVERY.json','work/publication-130/github-source-verified.json','work/publication-130/sourceforge-default-unchanged.json','work/publication-130/release-package.json','work/publication-130/finish-source.py']
git('add','-f','--',*names,env=env);tree=git('write-tree',env=env).decode().strip();commit=git('commit-tree',tree,'-p',parent,input=b'Record130 signed deliveries and pending installer publication\n\nPreserve complete matching source/hash receipts. VPS/SF data files are ready; existing public APK, feed and default installer remain128 until user approves exact130.\n').decode().strip()
git('push','--atomic','origin',commit+':refs/heads/main',commit+':refs/heads/codex/release-0.99.130');remote=git('ls-remote','origin','refs/heads/main').decode().split()[0];assert remote==commit and hashlib.sha256(index.read_bytes()).hexdigest()==indexHash
(Q/'github-final-verified.json').write_text(json.dumps({'commit':commit,'remoteMain':remote,'sourceCommit':parent,'normalIndexUnchanged':True,'APKPublished':False,'feedChanged':False},indent=2));print(json.dumps({'githubFinalCommit':commit,'remoteVerified':True,'localReleasePackageReady':True,'APKPublicationHeldForUserApproval':True}),flush=True)
