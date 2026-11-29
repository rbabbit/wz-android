from pathlib import Path
import importlib.util,json,urllib.request,hashlib,datetime
Q=Path('work/publication-142');s=importlib.util.spec_from_file_location('v',Path('work/publication-128/publish-vps.py'));v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
code=r'''
from pathlib import Path
import importlib.util,json,sys,re,shutil,contextlib,io
x=json.loads(sys.stdin.readline());s=importlib.util.spec_from_file_location('sf','/opt/wz2100-sourceforge/wz2100_sourceforge.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
release=m.read_release();assert release['versionCode']==95000242 and release['sha256']==x['sha256']
assert m.mirror_ready('0.99.142','Warzone-2100-Android-0.99.142.apk',release['sizeBytes']),'SourceForge public mirror not ready'
backup=Path(x['backup']);assert backup.parent==Path('/root/warzone-update-backups') and backup.is_dir()
saved=backup/'download-page-before-132.html'
if not saved.exists():shutil.copy2(m.PAGE,saved)
with contextlib.redirect_stdout(io.StringIO()):m.publish_link(release,'0.99.142','Warzone-2100-Android-0.99.142.apk')
page=m.PAGE.read_text();page,n=re.subn(r'(<span data-release-version>)[^<]*(</span>)',r'\g<1>0.99.142\2',page);assert n>=1
page,n=re.subn(r'(<span data-release-size>)[^<]*(</span>)',r'\g<1>289.47 MB\2',page);assert n==1
page,n=re.subn(r'(<code data-release-sha256>)[^<]*(</code>)',lambda m:m[1]+x['sha256']+m[2],page);assert n==1
page,n=re.subn(r'https://github.com/rbabbit/wz-android/tree/[^"<>]+','https://github.com/rbabbit/wz-android/tree/'+x['commit'],page);assert n==1
note='<p class="install-hint" data-startup-data-note>Small APK: 289.47 MB. First launch downloads 665 MiB of game data; existing cached data is reused. <a href="/downloads/warzone/README-0.99.142.md">Release notes</a>.</p>'
if 'data-startup-data-note' in page:
 page,n=re.subn(r'<p class="install-hint" data-startup-data-note>.*?</p>',lambda _:note,page,flags=re.S);assert n==1
if 'data-startup-data-note' not in page:
 page=page.replace('<p class="install-hint">','<p class="install-hint" data-startup-data-note>Small APK: 289.47 MB. First launch downloads 665 MiB of game data; existing cached data is reused. <a href="/downloads/warzone/README-0.99.142.md">Release notes</a>.</p><p class="install-hint">',1)
m.atomic_write(m.PAGE,page.encode(),m.PAGE.stat().st_mode&0o777)
folder=Path('/srv/wz2100/public/downloads/warzone');m.atomic_write(folder/'warzone2100-andriod.apk.sha256',(x['sha256']+'  warzone2100-andriod.apk\n').encode(),0o644);m.atomic_write(folder/'README-0.99.142.md',x['readme'].encode(),0o644)
print(json.dumps({'websiteUpdated':True,'sourceforgeMirrorReady':True,'version':'0.99.142','sizeMB':289.47,'sizeBytes':release['sizeBytes'],'sha256':release['sha256'],'sourceforgeURL':'https://sourceforge.net/projects/warzone2100-andriod/files/0.99.142/Warzone-2100-Android-0.99.142.apk/download','pageBackup':str(saved),'staticFallbackMetadataUpdated':True,'sourceLinkCommit':x['commit']}))
'''
a=json.loads((Q/'DELIVERY.json').read_text())['smallAPK'];deploy=json.loads((Q/'vps-deployment.json').read_text());g=json.loads((Q/'github-source-verified.json').read_text())
x=v.remote(code,{'sha256':a['sha256'],'backup':deploy['backup'],'commit':g['commit'],'readme':(Q/'README.md').read_text()});(Q/'website-published.json').write_text(json.dumps(x,indent=2));print(json.dumps(x),flush=True)
with urllib.request.urlopen('https://wz2100.uk/download/?release=0.99.142',timeout=30) as r:page=r.read().decode()
assert x['sourceforgeURL'] in page and '289.47 MB' in page and a['sha256'] in page and g['commit'] in page
with urllib.request.urlopen('https://wz2100.uk/downloads/warzone/latest.json',timeout=30) as r:feed=json.load(r)
assert (feed['versionCode'],feed['sizeBytes'],feed['sha256'])==(95000242,a['bytes'],a['sha256'])
req=urllib.request.Request(feed['apkUrl'],headers={'Range':'bytes=0-3','Accept-Encoding':'identity'})
with urllib.request.urlopen(req,timeout=30) as r:
 assert r.status in (200,206) and r.read(4)==b'PK\x03\x04';assert (r.headers.get('Content-Range')=='bytes 0-3/'+str(a['bytes'])) if r.status==206 else r.headers.get('Content-Length')==str(a['bytes'])
record={'publicWebsiteNewSourceForgeLinkHashSizeVerified':True,'publicVPSFeedVerified':True,'publicVPSAPKSizeAndSignatureHeaderVerified':True,'transferSHA256PreviouslyVerified':True,'fullHTTPReadbackPerformed':False,'testsRun':False};(Q/'public-verified.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
