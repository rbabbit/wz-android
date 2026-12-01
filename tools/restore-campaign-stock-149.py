"""Give Campaign its own retained, pre-enlargement runtime; never replace other modes."""
from pathlib import Path
import zipfile,hashlib,json,os
R=Path(__file__).resolve().parents[1];Q=R/'work/campaign-mp-scale-149';Q.mkdir(parents=True,exist_ok=True)
APK=Path('C:/timerApp/releases/0.99.144-local/Warzone-2100-Android-0.99.144-Audit-Fixes-Test-r4.apk')
A=R/'app/src/main/assets/warzone'
with zipfile.ZipFile(APK) as z:
 js=z.read('assets/warzone/warzone2100-campaign.js').decode();wasm=z.read('assets/warzone/warzone2100.wasm')
old='warzone2100.wasm';new='warzone2100-campaign-stock.wasm'
if js.count(old)!=1:raise RuntimeError('Unexpected Campaign WASM loader reference')
js=js.replace(old,new,1)
rows=[]
for path,data in [(A/'warzone2100-campaign.js',js.encode()),(A/new,wasm)]:
 backup=Q/'before'/path.relative_to(R);backup.parent.mkdir(parents=True,exist_ok=True)
 if path.exists() and not backup.exists():backup.write_bytes(path.read_bytes())
 temp=path.with_name(path.name+'.campaign-stock-new');temp.write_bytes(data);os.replace(temp,path)
 rows.append({'file':path.relative_to(R).as_posix(),'sha256':hashlib.sha256(data).hexdigest()})
(Q/'CAMPAIGN-STOCK.json').write_text(json.dumps({'baselineAPK':str(APK),'baselineVersion':'0.99.144 r4','unitAndDefenceScale':'Original native size','runtimeIsolatedFromOtherModes':True,'files':rows},indent=2))
print('Restored isolated original-size Campaign runtime from retained 144 r4.')
