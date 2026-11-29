from pathlib import Path
import json,urllib.request,datetime
Q=Path(__file__).resolve().parent;d=json.loads((Q/'DELIVERY.json').read_text());a=d['smallAPK']
with urllib.request.urlopen('https://wz2100.uk/downloads/warzone/latest.json?release=0.99.142',timeout=30) as response:feed=json.load(response)
assert (feed['versionCode'],feed['sizeBytes'],feed['sha256'])==(95000242,a['bytes'],a['sha256'])
assert feed['notes']==(Q/'update-notes.txt').read_text().strip()
record={'VPSFeedAndExactHashVerified':True,'playerFacingNotesExactlyMatch':True,'recordedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat()}
try:
    request=urllib.request.Request('https://sourceforge.net/projects/warzone2100-andriod/best_release.json?release=0.99.142',headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(request,timeout=30) as response:best=json.load(response)
    (Q/'sourceforge-best-release.json').write_text(json.dumps(best,indent=2))
    record['SourceForgePublicDefault142Verified']='0.99.142' in json.dumps(best)
except Exception as e:record['SourceForgePublicDefaultFetch']=str(e)
(Q/'final-public-verified.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
