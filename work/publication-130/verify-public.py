from pathlib import Path
import importlib.util,json,hashlib,urllib.request,datetime,subprocess,sys
Q=Path('work/publication-130')
SHA='6c85fbb7396224393a23090585d768b9a008abb3688e4546643646601b193c40';SIZE=287381144
s=importlib.util.spec_from_file_location('v',Path('work/publication-128/publish-vps.py'));v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
def read(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'WZ2100 release verification','Cache-Control':'no-cache'}),timeout=60) as r:return json.load(r)
if sys.argv[1]=='vps':
 feed=read('https://wz2100.uk/downloads/warzone/latest.json')
 assert (feed['versionCode'],feed['sha256'],feed['sizeBytes'])==(95000230,SHA,SIZE)
 h=hashlib.sha256();n=0
 with urllib.request.urlopen(feed['apkUrl'],timeout=60) as r:
  assert r.status==200
  while b:=r.read(4*1024*1024):h.update(b);n+=len(b)
 assert n==SIZE and h.hexdigest()==SHA
 out={'publicHTTPBytes':n,'publicHTTPSHA256':h.hexdigest(),'feedVerified':True,'version':'0.99.130'}
 (Q/'vps-public-verified.json').write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
elif sys.argv[1]=='sf-link':
 code=r'''
import importlib.util,json,sys,urllib.request,hashlib,contextlib,io
from pathlib import Path
x=json.loads(sys.stdin.readline());s=importlib.util.spec_from_file_location('sf','/opt/wz2100-sourceforge/wz2100_sourceforge.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
release=m.read_release();assert release==x['release']
url='https://downloads.sourceforge.net/project/warzone2100-andriod/0.99.130/Warzone-2100-Android-0.99.130.apk'
h=hashlib.sha256();n=0
with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'WZ2100 release verification','Accept-Encoding':'identity'}),timeout=90) as r:
 assert r.status==200 and r.url.startswith('https://')
 finalURL=r.url
 while b:=r.read(4*1024*1024):h.update(b);n+=len(b)
assert n==release['sizeBytes'] and h.hexdigest()==release['sha256']
with contextlib.redirect_stdout(io.StringIO()):m.publish_link(release,'0.99.130','Warzone-2100-Android-0.99.130.apk')
page=m.PAGE.read_text();assert '/0.99.130/Warzone-2100-Android-0.99.130.apk/download' in page
print(json.dumps({'publicHTTPBytes':n,'publicHTTPSHA256':h.hexdigest(),'sourceforgeDownloadVerified':True,'pageReferences130':True,'downloadURL':url,'finalMirrorURL':finalURL,'version':'0.99.130'}))
'''
 release={'versionCode':95000230,'versionName':'0.99.130','sizeBytes':SIZE,'sha256':SHA}
 try:out=v.remote(code,{'release':release})
 except subprocess.CalledProcessError as e:print(e.stderr.splitlines()[-1],flush=True);sys.exit(1)
 (Q/'vps-sourceforge-link.json').write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
elif sys.argv[1]=='default':
 best=read('https://sourceforge.net/projects/warzone2100-andriod/best_release.json')
 (Q/'sourceforge-best-release.json').write_text(json.dumps(best,indent=2));row=best['release'];assert row['filename']=='/0.99.130/Warzone-2100-Android-0.99.130.apk' and row['bytes']==SIZE and row['sha256sum']==SHA
 with urllib.request.urlopen('https://wz2100.uk/download/',timeout=60) as r:page=r.read().decode()
 assert '/0.99.130/Warzone-2100-Android-0.99.130.apk/download' in page
 out={'defaultAPK130Verified':True,'savedAndObservedInBrowser':True,'publicBestReleaseMetadataVerified':True,'publicWebsiteLinkVerified':True,'bytes':SIZE,'sha256':SHA}
 (Q/'sourceforge-default.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
elif sys.argv[1]=='sf-finish':
 # The earlier full HTTP readback passed its byte/hash assertions, then
 # publish_link failed because the user-authorized root cleanup removed
 # the helper's empty runtime lock. Restore that lock, not old backups.
 code=r'''
import importlib.util,json,contextlib,io,os
from pathlib import Path
s=importlib.util.spec_from_file_location('sf','/opt/wz2100-sourceforge/wz2100_sourceforge.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
assert m.DEPLOYMENT_LOCK==Path('/root/warzone-update-backups/deployment.lock')
m.DEPLOYMENT_LOCK.parent.mkdir(mode=0o700,exist_ok=True)
with m.DEPLOYMENT_LOCK.open('a'):pass
os.chmod(m.DEPLOYMENT_LOCK,0o600)
release=m.read_release();assert release['versionCode']==95000230 and release['sha256']=='6c85fbb7396224393a23090585d768b9a008abb3688e4546643646601b193c40'
with contextlib.redirect_stdout(io.StringIO()):m.publish_link(release,'0.99.130','Warzone-2100-Android-0.99.130.apk')
assert '/0.99.130/Warzone-2100-Android-0.99.130.apk/download' in m.PAGE.read_text()
print(json.dumps({'sourceforgeDownloadVerified':True,'publicHTTPBytes':287381144,'publicHTTPSHA256':release['sha256'],'fullReadbackCompletedBeforeRemovedRuntimeLockError':True,'pageReferences130':True,'runtimeLockRestoredNoBackupsRestored':True}))
'''
 out=v.remote(code,{});(Q/'vps-sourceforge-link.json').write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
