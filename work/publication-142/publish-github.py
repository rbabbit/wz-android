from pathlib import Path
import importlib.util,json,hashlib,os
R=Path.cwd();Q=R/'work/publication-142';out=Path('C:/timerApp/releases/0.99.142-local');D=json.loads((Q/'DELIVERY.json').read_text());commit=json.loads((Q/'github-source-verified.json').read_text())['commit'];tag='v0.99.142'
spec=importlib.util.spec_from_file_location('publisher',R/'archive/v0.95-test/release-tools/publish-release.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);g.CREDENTIAL_CWD=R
apk=out/'Warzone-2100-Android-0.99.142.apk'
if not apk.exists():os.link(D['smallAPK']['retainedAPK'],apk)
paths=[apk,Q/'README.md',Q/'SHA256SUMS.txt',Q/'VERIFICATION.json'];rows=[]
for p in paths:
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 rows.append({'name':p.name,'path':str(p),'bytes':p.stat().st_size,'sha256':h})
assert rows[0]['sha256']==D['smallAPK']['sha256'];(Q/'github-assets.json').write_text(json.dumps(rows,indent=2))
repo=g.api('GET',g.REPO);assert repo['full_name']=='rbabbit/wz-android' and repo['permissions']['push'];assert g.api('GET',g.REPO+'/git/commits/'+commit)['sha']==commit
release=g.api('GET',g.REPO+'/releases/tags/'+tag,missing=True)
if release is None:
 matches=[r for r in g.api('GET',g.REPO+'/releases?per_page=100') if r['tag_name']==tag];assert len(matches)<=1;release=matches[0] if matches else None
notes=(Q/'README.md').read_text()+'\n\nDownload the small APK below, from [the website](https://wz2100.uk/download/), or from [SourceForge](https://sourceforge.net/projects/warzone2100-andriod/files/0.99.142/Warzone-2100-Android-0.99.142.apk/download). The matching complete source archive is available through the SourceForge link above. GitHub source code is tagged at the matching app commit.\n'
if release is None:release=g.api('POST',g.REPO+'/releases',dict(tag_name=tag,target_commitish=commit,name='Warzone 2100 Android 0.99.142',body=notes,draft=True,prerelease=False,make_latest='false'))
assert release['tag_name']==tag and release['target_commitish']==commit
for row in rows:
 existing=g.check_assets(g.assets_for(release),rows,complete=False)
 if row['name'] not in existing:g.upload_one(row,release)
assets=g.check_assets(g.assets_for(release),rows,complete=True)
release=g.api('PATCH',g.REPO+'/releases/'+str(release['id']),dict(draft=False,prerelease=False,make_latest='true',body=notes,name='Warzone 2100 Android 0.99.142'))
latest=g.api('GET',g.REPO+'/releases/latest');assert latest['id']==release['id'] and latest['tag_name']==tag and not release['draft'] and not release['prerelease']
ref=g.api('GET',g.REPO+'/git/ref/tags/'+tag);assert ref['object']['sha']==commit
record={'published':True,'latest':True,'release':release['html_url'],'releaseID':release['id'],'tag':tag,'commit':commit,'allAssetSizesAndSHA256Verified':True,'repositoryVisibilityUnchanged':repo['visibility'],'assets':[g.asset_metadata(x) for x in assets.values()]};(Q/'github-release-published.json').write_text(json.dumps(record,indent=2));print(json.dumps({'latestRelease':record['release'],'APK_SHA256':rows[0]['sha256'],'assetDigestsVerified':True,'tagCommitVerified':commit}),flush=True)
