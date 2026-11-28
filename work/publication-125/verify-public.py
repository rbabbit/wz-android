"""Read-only full public HTTPS download checks; never stages large downloads."""
from pathlib import Path
import importlib.util,json,sys
Q=Path('work/publication-125')
s=importlib.util.spec_from_file_location('v',Q/'publish-vps.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
CODE=r'''
from hashlib import sha256
from urllib.request import Request,urlopen
from urllib.parse import urlsplit
import json,sys
r=json.loads(sys.stdin.readline());urls=r['urls'];last=None
for url in urls:
 try:
  request=Request(url,headers={'Accept-Encoding':'identity','User-Agent':'WZ2100 release integrity check'})
  with urlopen(request,timeout=120) as response:
   if response.status!=200 or urlsplit(response.url).scheme!='https':raise RuntimeError('Unexpected public HTTPS response')
   h=sha256();n=0
   while True:
    data=response.read(4*1024*1024)
    if not data:break
    h.update(data);n+=len(data)
   if n!=r['bytes'] or h.hexdigest()!=r['sha256']:raise RuntimeError('Public download bytes/hash differ')
   print(json.dumps({'verified':True,'url':url,'finalHost':urlsplit(response.url).hostname,'bytes':n,'sha256':h.hexdigest(),'fullPublicHTTPSDownload':True}));break
 except Exception as e:last=type(e).__name__
else:raise RuntimeError('Public download verification failed: '+str(last))
'''
mode=sys.argv[1]
base='https://downloads.sourceforge.net/project/warzone2100-andriod/0.99.125/Warzone-2100-Android-0.99.125.apk'
urls=[base,base.replace('downloads.sourceforge.net','netix.dl.sourceforge.net'),base.replace('downloads.sourceforge.net','pilotfiber.dl.sourceforge.net')] if mode=='sf' else ['https://wz2100.uk/downloads/warzone/warzone2100-andriod.apk']
record=v.remote(CODE,dict(urls=urls,bytes=1020060580,sha256='91d5e260f0e152bfb81fd941f53bfd9cc556a6dc27ecccb9f935b4ae9e66c149'))
(Q/(mode+'-public-download-verified.json')).write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2))
