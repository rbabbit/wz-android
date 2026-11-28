from pathlib import Path
import importlib.util,json,hashlib,sys
r=Path.cwd();q=r/'work/publication-125';out=Path('C:/timerApp/releases/0.99.125-publication')
spec=importlib.util.spec_from_file_location('github_upload',r/'archive/v0.95-test/release-tools/publish-release.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);g.CREDENTIAL_CWD=r
tag='v0.99.125';commit=json.loads((q/'git-commit.json').read_text())['commit']
def row(p):return dict(name=p.name,path=str(p),bytes=p.stat().st_size,sha256=g.digest(p))
def prepare():
 d=json.loads((r/'work/rewards-feedback-119/DELIVERY.json').read_text());parts=json.loads((q/'source-parts.json').read_text())
 readme=out/'SOURCE-README.txt';readme.write_text(f'''Warzone 2100 Android 0.99.125 complete source

Download both numbered Complete-Source.zip.001 and .002 parts and Join-Source.ps1 into one folder. Run the PowerShell script to verify the parts, join them and verify the complete ZIP. Other systems may concatenate the two numbered parts as binary data in numeric order.

Whole ZIP bytes: {d['sourceBytes']}
Whole ZIP SHA256: {d['sourceSHA256']}

This is the matching complete delivered source with actual engine/assets and retained historical source. GitHub automatic source ZIPs may contain existing Git LFS pointers. Signing credentials are supplied separately. Read README-REWARDS-FEEDBACK-0.99.125.md and the retained per-change audits after extraction. Release-publication records are separate from the original frozen local delivery metadata; the user's later explicit authorization allows this publication.
''',encoding='utf-8')
 join=out/'Join-Source.ps1'
 lines=["$ErrorActionPreference = 'Stop'","$folder = $PSScriptRoot", "$target = Join-Path $folder 'Warzone-2100-Android-0.99.125-Complete-Source.zip'", "if (Test-Path -LiteralPath $target) { throw 'Output already exists; nothing was overwritten.' }",'$parts = @(']
 for a in parts:lines.append("  @{ Name = '"+a['name']+"'; SHA256 = '"+a['sha256']+"'; Bytes = "+str(a['bytes'])+" }")
 lines += [')',"foreach ($part in $parts) {",'  $path = Join-Path $folder $part.Name',"  if ((Get-Item -LiteralPath $path).Length -ne $part.Bytes -or (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $part.SHA256) { throw 'Part verification failed.' }",'}',"$outputStream = [IO.File]::Open($target, [IO.FileMode]::CreateNew)",'try { foreach ($part in $parts) { $inputStream = [IO.File]::OpenRead((Join-Path $folder $part.Name)); try { $inputStream.CopyTo($outputStream) } finally { $inputStream.Dispose() } } } finally { $outputStream.Dispose() }',"if ((Get-Item -LiteralPath $target).Length -ne "+str(d['sourceBytes'])+" -or (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() -ne '"+d['sourceSHA256']+"') { throw 'Joined ZIP verification failed.' }", "Write-Output ('Verified complete source: ' + $target)"]
 join.write_text('\n'.join(lines)+'\n',encoding='utf-8')
 apk=Path(d['apk']);assert g.digest(apk)==d['apkSHA256']
 rows=[row(apk),*parts,row(readme),row(join)]
 evidence=out/'VERIFICATION-0.99.125.json';evidence.write_bytes((r/'work/rewards-feedback-119/VERIFICATION.json').read_bytes());rows.append(row(evidence))
 sums=out/'SHA256SUMS.txt';sums.write_text(''.join(x['sha256']+'  '+x['name']+'\n' for x in rows)+d['sourceSHA256']+'  Warzone-2100-Android-0.99.125-Complete-Source.zip\n',encoding='utf-8');rows.append(row(sums));(q/'assets.json').write_text(json.dumps(rows,indent=2));print('Prepared',len(rows),'release assets',flush=True)
def main():
 if sys.argv[1]=='prepare':prepare();return
 rows=json.loads((q/'assets.json').read_text());repo=g.api('GET',g.REPO);assert repo['full_name']=='rbabbit/wz-android' and repo['permissions']['push']
 assert g.api('GET',g.REPO+'/git/commits/'+commit)['sha']==commit
 release=g.api('GET',g.REPO+'/releases/tags/'+tag,missing=True)
 if release is None:
  # Authenticated drafts are not always returned by the tag endpoint.
  matches=[a for a in g.api('GET',g.REPO+'/releases?per_page=100') if a['tag_name']==tag];assert len(matches)<=1;release=matches[0] if matches else None
 if release is None:release=g.api('POST',g.REPO+'/releases',dict(tag_name=tag,target_commitish=commit,name='Warzone 2100 Android 0.99.125',body=(q/'release-notes.md').read_text(),draft=True,prerelease=False,make_latest='false'))
 assert release['tag_name']==tag and release['target_commitish']==commit
 (q/'github-draft.json').write_text(json.dumps({'id':release['id'],'commit':commit,'url':release['html_url']},indent=2))
 for a in rows:
  existing=g.check_assets(g.assets_for(release),rows,complete=False)
  if a['name'] not in existing:g.upload_one(a,release)
  else:print('Verified existing asset',a['name'],flush=True)
 exact=g.check_assets(g.assets_for(release),rows,complete=True)
 if release['draft']:release=g.api('PATCH',g.REPO+'/releases/'+str(release['id']),dict(draft=False,prerelease=False,make_latest='true'))
 assert not release['draft'] and not release['prerelease'];assert g.api('GET',g.REPO+'/releases/latest')['id']==release['id']
 record=dict(published=True,version='0.99.125',commit=commit,release=release['html_url'],repositoryVisibility=repo['visibility'],visibilityChanged=False,latest=True,allAssetHashesVerified=True,assets=[g.asset_metadata(a) for a in exact.values()])
 (q/'github-published.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2),flush=True)
if __name__=='__main__':main()
