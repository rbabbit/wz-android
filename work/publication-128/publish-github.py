from pathlib import Path
import importlib.util,json,hashlib,sys
r=Path.cwd();q=r/'work/publication-128';out=Path('C:/timerApp/releases/0.99.128-publication')
spec=importlib.util.spec_from_file_location('github_upload',r/'archive/v0.95-test/release-tools/publish-release.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);g.CREDENTIAL_CWD=r
tag='v0.99.128';commit=json.loads((q/'github-source-complete.json').read_text())['commit']
def main():
 rows=json.loads((q/'assets.json').read_text());repo=g.api('GET',g.REPO);assert repo['full_name']=='rbabbit/wz-android' and repo['permissions']['push']
 assert g.api('GET',g.REPO+'/git/commits/'+commit)['sha']==commit
 release=g.api('GET',g.REPO+'/releases/tags/'+tag,missing=True)
 if release is None:
  # Authenticated drafts are not always returned by the tag endpoint.
  matches=[a for a in g.api('GET',g.REPO+'/releases?per_page=100') if a['tag_name']==tag];assert len(matches)<=1;release=matches[0] if matches else None
 if release is None:release=g.api('POST',g.REPO+'/releases',dict(tag_name=tag,target_commitish=commit,name='Warzone 2100 Android 0.99.128',body=(q/'release-notes.md').read_text(),draft=True,prerelease=False,make_latest='false'))
 assert release['tag_name']==tag and release['target_commitish']==commit
 (q/'github-draft.json').write_text(json.dumps({'id':release['id'],'commit':commit,'url':release['html_url']},indent=2))
 for a in rows:
  existing=g.check_assets(g.assets_for(release),rows,complete=False)
  if a['name'] not in existing:g.upload_one(a,release)
  else:print('Verified existing asset',a['name'],flush=True)
 exact=g.check_assets(g.assets_for(release),rows,complete=True)
 if release['draft']:release=g.api('PATCH',g.REPO+'/releases/'+str(release['id']),dict(tag_name=tag,target_commitish=commit,draft=False,prerelease=False,make_latest='true'))
 assert not release['draft'] and not release['prerelease'];assert g.api('GET',g.REPO+'/releases/latest')['id']==release['id']
 record=dict(published=True,version='0.99.128',commit=commit,release=release['html_url'],repositoryVisibility=repo['visibility'],visibilityChanged=False,latest=True,allAssetHashesVerified=True,assets=[g.asset_metadata(a) for a in exact.values()])
 (q/'github-published.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2),flush=True)
if __name__=='__main__':main()
