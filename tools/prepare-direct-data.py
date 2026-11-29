"""Prepare immutable game-data payloads and the APK-bound integrity manifest."""
from pathlib import Path
import hashlib,json,os
R=Path(__file__).resolve().parents[1];Q=R/'work/direct-data-130';P=Q/'payload';P.mkdir(parents=True,exist_ok=True)
rows=[]
for base in [R/'warzone-data/src/main/assets',R/'app/src/main/assets']:
 for p in sorted(base.rglob('*.data')):
  name=p.relative_to(base).as_posix()
  with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
  target=P/(h+'.data')
  if not target.exists():os.link(p,target)
  assert target.stat().st_size==p.stat().st_size
  rows.append(dict(path=name,bytes=p.stat().st_size,sha256=h,
   url='https://wz2100.uk/downloads/warzone/data-v1/'+h+'.data',
   mirror='https://downloads.sourceforge.net/project/warzone2100-andriod/game-data/v1/'+h+'.data'))
assert len(rows)==9 and len({x['path'] for x in rows})==9
manifest={'schemaVersion':1,'files':sorted(rows,key=lambda x:x['path'])}
encoded=(json.dumps(manifest,indent=2)+'\n').encode()
(R/'app/src/main/assets/direct-game-data.json').write_bytes(encoded)
(Q/'manifest.json').write_bytes(encoded)
(Q/'PAYLOAD.json').write_text(json.dumps(dict(files=rows,bytes=sum(x['bytes'] for x in rows),manifestSHA256=hashlib.sha256(encoded).hexdigest()),indent=2))
print(json.dumps({'files':len(rows),'bytes':sum(x['bytes'] for x in rows),'MiB':round(sum(x['bytes'] for x in rows)/1024**2,1),'manifestSHA256':hashlib.sha256(encoded).hexdigest()}))
