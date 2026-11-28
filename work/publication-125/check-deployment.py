"""Verify the live update identity, public page link and retained fallback."""
from pathlib import Path
import importlib.util,json,urllib.request,re
Q=Path('work/publication-125')
s=importlib.util.spec_from_file_location('v',Q/'publish-vps.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
code=r'''
from pathlib import Path
from hashlib import file_digest
import json,re,sys
r=json.loads(sys.stdin.readline());backup=Path(r['backup']);p=Path('/srv/wz2100/public')
mirror=json.loads(Path('/var/lib/wz2100-sourceforge/mirror.json').read_text())
page=(p/'download/index.html').read_text();links=re.findall(r'<a[^>]*data-sourceforge-download[^>]*>',page)
assert len(links)==1 and '/0.99.125/Warzone-2100-Android-0.99.125.apk/download' in links[0]
assert mirror['versionCode']==95000225 and mirror['stage']=='linked'
old=json.loads((backup/'latest.json').read_text());apk=backup/'warzone2100-andriod.apk'
assert old['versionCode']==95000219 and apk.stat().st_size==old['sizeBytes']
with apk.open('rb') as f:assert file_digest(f,'sha256').hexdigest()==old['sha256']
print(json.dumps({'linked':True,'mirror':mirror,'sourceforgeLink':links[0],'previousVersion':old['versionName'],'previousBackupHashVerified':True}))
'''
feedurl='https://wz2100.uk/downloads/warzone/latest.json'
with urllib.request.urlopen(feedurl,timeout=60) as f:feed=json.load(f)
assert feed['versionCode']==95000225 and feed['versionName']=='0.99.125'
assert feed['sha256']=='91d5e260f0e152bfb81fd941f53bfd9cc556a6dc27ecccb9f935b4ae9e66c149' and feed['sizeBytes']==1020060580
assert feed['apkUrl']=='https://wz2100.uk/downloads/warzone/warzone2100-andriod.apk'
with urllib.request.urlopen('https://wz2100.uk/download/',timeout=60) as f:html=f.read().decode()
links=re.findall(r'<a[^>]*data-sourceforge-download[^>]*>',html)
assert len(links)==1 and '/0.99.125/Warzone-2100-Android-0.99.125.apk/download' in links[0]
deployment=json.loads((Q/'vps-deployment.json').read_text());details=v.remote(code,{'backup':deployment['backup']})
record=dict(verified=True,externalFeed=feed,externalPage='https://wz2100.uk/download/',externalSourceForgeLink=links[0],**details)
(Q/'vps-live-verified.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2))
