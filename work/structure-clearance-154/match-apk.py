from pathlib import Path
import zipfile,json,hashlib
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
build=json.loads((Q/'BUILD-r3.json').read_text());apk=Path(build['candidate'])
paths=[e['file'] for e in json.loads((Q/'INTEGRATION.json').read_text())['engines']]
paths += ['app/src/main/assets/warzone/warzone2100-campaign-stock.wasm']
paths += ['app/src/main/assets/warzone/index.html']
paths += ['app/src/main/assets/warzone-intelligence.js']
paths += ['app/src/main/assets/'+x for x in ['warzone-command-pages.js','warzone/ui/command-wheel.js','warzone/ui/command-wheel.css','warzone/ui/unit-previews.js','warzone/ui/native-battle-controls.js','warzone/quick-towers.js','warzone/world-build.js']]
paths += ['app/src/main/assets/multiplayer/mobile-ui-runtime.js','app/src/main/assets/warzone/quick-towers-rules.js']
rows=[]
with zipfile.ZipFile(apk)as z:
 for path in dict.fromkeys(paths):
  local=hashlib.sha256((R/path).read_bytes()).hexdigest();packed=hashlib.sha256(z.read('assets/'+path.split('/src/main/assets/',1)[1])).hexdigest()
  rows.append({'path':path,'matches':local==packed,'sha256':local});assert local==packed,path
 before=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs/Warzone-2100-Android-0.99.153-Build-Grid-Test.apk')
 with zipfile.ZipFile(before)as old:
  a=json.loads(old.read('assets/direct-game-data.json'));b=json.loads(z.read('assets/direct-game-data.json'))
  assert a['files']==b['files'],'External cache payloads changed'
  cache={'unchanged':True,'files':len(b['files']),'priorApkPreserved':before.exists()}
(Q/'APK-SOURCE-MATCH.json').write_text(json.dumps({'apkSha256':build['sha256'],'assets':rows,'javaSourceSha256':hashlib.sha256((R/'app/src/main/java/com/rbabbit/blocknight/warzone/BattleControls.java').read_bytes()).hexdigest(),'dataCache':cache},indent=2))
print('Exact APK/source assets match:',len(rows),'unchanged external cache files:',cache['files'])
