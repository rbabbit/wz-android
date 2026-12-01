from pathlib import Path
import json,zipfile,hashlib
q=Path('work/line-build-156');b=json.loads((q/'BUILD-r4.json').read_text());old=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs/Warzone-2100-Android-0.99.155-Settings-Menu-Size-Test.apk')
with zipfile.ZipFile(old)as a,zipfile.ZipFile(b['candidate'])as z:
 before={i.filename:i.CRC for i in a.infolist()};after={i.filename:i.CRC for i in z.infolist()};names=[n for n in after if n.startswith('assets/')and not n.startswith('assets/dexopt/')and(before.get(n)!=after[n])];print('Changed assets',names)
 records=[]
 for n in names:
  p=Path('app/src/main')/n;assert p.is_file(),n;sha=hashlib.sha256(z.read(n)).hexdigest();assert sha==hashlib.sha256(p.read_bytes()).hexdigest();records.append({'path':p.as_posix(),'sha256':sha})
 native=[n for n in after if n.endswith('.wasm')or n=='assets/direct-game-data.json'];assert all(before[n]==after[n]for n in native)
(q/'APK-SOURCE-MATCH.json').write_text(json.dumps({'apkSHA256':b['sha256'],'changedAssets':records,'allNativeEnginesAndNineCachePayloadsUnchanged':True,'nativeAndCacheEntries':native},indent=2))
