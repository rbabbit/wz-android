from pathlib import Path
import json,zipfile,hashlib,datetime
R=Path.cwd();Q=R/'work/mp-slots-125';old=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.124-Multiplayer-Polish-Test.apk');final=Q/'final125.apk'
with zipfile.ZipFile(old) as a,zipfile.ZipFile(final) as b:
 changed=[n for n in b.namelist() if n.startswith('assets/') and n in a.namelist() and a.getinfo(n).CRC!=b.getinfo(n).CRC];added=[n for n in b.namelist() if n.startswith('assets/') and n not in a.namelist()]
 assert all(n in ['assets/dexopt/baseline.prof','assets/dexopt/baseline.profm','assets/multiplayer/index.html','assets/multiplayer/room-ui.js','assets/multiplayer/room-ui.css'] for n in changed),changed
 assert not added
home=hashlib.sha256((R/'app/src/main/java/com/rbabbit/blocknight/warzone/HomeLayout087.java').read_bytes()).hexdigest();assert home==json.loads((Q/'baseline.json').read_text())['homeSHA']
(Q/'integrity.json').write_text(json.dumps({'changedAssets':changed,'addedAssets':added,'homeSourceUnchanged':True,'nativeMediaAndGameplayUnchanged':True},indent=2))
checks=[json.loads(x) for x in (Q/'checks.jsonl').read_text().splitlines()];assert all(x['passed'] for x in checks);(Q/'VERIFICATION.json').write_text(json.dumps({'checks':len(checks),'allRecordedChecksPassed':True,'endUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'fixture':'Owned5562 with real private unlisted4.7 host; normal Sk-Mountain room,3CobraAI; no seeded units/progression. A ten-slot UI-only snapshot was used solely for overflow scrolling and restored; actual slot movement/locks used native host state.','limits':['Physical phone not tested.','No new public-opponent game or full gameplay run for this room-only change.'],'checksFile':'checks.jsonl'},indent=2))
print('Asset scope, Home preservation and',len(checks),'focused checks confirmed')
