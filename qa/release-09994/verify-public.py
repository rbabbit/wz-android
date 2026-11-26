from pathlib import Path
import hashlib,json,urllib.request,time
Q=Path(__file__).resolve().parent;start=time.monotonic()
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args):raise RuntimeError('Unexpected canonical URL redirect')
try:
 d=json.loads((Q/'vps-deployment.json').read_text());feed=d['feed'];apk=Path(json.loads((Q/'vps-candidate.json').read_text())['localAPK']);size=apk.stat().st_size
 opener=urllib.request.build_opener(NoRedirect());url=feed['apkUrl']
 def req(u,**kw):return opener.open(urllib.request.Request(u,headers={'Accept-Encoding':'identity','Cache-Control':'no-cache',**kw.pop('headers',{})},**kw),timeout=25)
 with req('https://wz2100.uk/downloads/warzone/latest.json') as r:public=json.loads(r.read(32768));assert r.status==200
 assert public==feed
 with req(url,method='HEAD') as r:assert r.status==200 and int(r.headers['Content-Length'])==size
 ranges=[]
 for startpos in [0,size-65536]:
  end=startpos+65535
  with req(url,headers={'Range':f'bytes={startpos}-{end}'}) as r:
   assert r.status==206 and r.headers['Content-Range']==f'bytes {startpos}-{end}/{size}';data=r.read(65537);assert len(data)==65536
  with apk.open('rb') as f:f.seek(startpos);assert data==f.read(65536)
  ranges.append({'start':startpos,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
 result={'passed':True,'url':url,'feedMatches':True,'httpsContentLengthMatches':True,'publicByteRanges':ranges,'remoteFullSHA256Verified':d['stagedSHA256Verified'],'fullHTTPDownloadPerformed':False,'candidateAPK_SHA256':feed['sha256'],'previousReleasePreserved':d['previousAPKPreserved']}
 (Q/'public-verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
finally:
 p=Q/'budget.json';b=json.loads(p.read_text());b['stages'].append({'stage':'published HTTPS feed/length/byte-range verification','seconds':time.monotonic()-start});b['usedSeconds']=sum(x['seconds'] for x in b['stages']);p.write_text(json.dumps(b,indent=2))
