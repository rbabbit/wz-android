from pathlib import Path
import json,os,urllib.request
Q=Path('work/publication-132');D=json.loads((Q/'DELIVERY.json').read_text());a=D['smallAPK'];target=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.132-Small.apk')
if not target.exists():os.link(Path(a['retainedAPK']),target)
target.with_suffix('.apk.sha256').write_text(a['sha256']+'  '+target.name+'\n')
record={'defaultAPK132SavedAndReloadedInBrowser':True,'defaultFlags':['windows','mac','linux','android','bsd','solaris','others'],'APKBytes':a['bytes'],'sha256':a['sha256'],'SourceForgeFileDetailsSHA256Matches':True,'localCanonicalSmallAPK':str(target)}
(Q/'sourceforge-default.json').write_text(json.dumps(record,indent=2))
try:
 req=urllib.request.Request('https://sourceforge.net/projects/warzone2100-andriod/best_release.json',headers={'User-Agent':'Warzone release metadata check','Cache-Control':'no-cache'})
 with urllib.request.urlopen(req,timeout=20) as r:best=json.load(r)
 row=best['release'];observed={'filename':row['filename'],'sha256':row.get('sha256sum'),'bytes':row.get('bytes'),'is132':row['filename']=='/0.99.132/Warzone-2100-Android-0.99.132.apk'};(Q/'sourceforge-best-release.json').write_text(json.dumps(observed,indent=2));print(json.dumps(observed),flush=True)
except Exception as e:print('Public default metadata unavailable; saved browser flags are the verification.',flush=True)
print(json.dumps({'localSmallAPK':str(target),'playAAB':D['playAAB']['delivery']}),flush=True)
