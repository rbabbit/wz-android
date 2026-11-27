from pathlib import Path
import hashlib,json,runpy,zipfile
r=Path.cwd();q=r/'work/hq-art-correction-114'
package=runpy.run_path(str(r/'tools/integrate-native-runtime.py'))['package_call']
with zipfile.ZipFile(q/'before-steering-native.zip') as old:
 for name in old.namelist():
  if name.endswith('.js'):
   assert package(old.read(name).decode())[2]==package((r/'app/src/main/assets'/name).read_text(encoding='utf8'))[2],name
before=json.loads((r/'vendor/native-099/native-build.json').read_text())
old=next(row for row in before['links'] if row['variant']=='shared')['isolatedCommand']
new=json.loads((r/'vendor/native-steering-114/raw/shared/steering-build.json').read_text())
assert new['steering'] is True
diff=[(a,b) for a,b in zip(old,new['isolatedCommand']) if a!=b]
assert len(old)==len(new['isolatedCommand']) and len(diff)==4,diff
assert all(any(s in a and s in b for s in ['hci.cpp.o','order.cpp.o','keybind.cpp.o','warzone2100.html']) for a,b in diff),diff
wasm=r/'app/src/main/assets/warzone/warzone2100.wasm'
assert hashlib.sha256(wasm.read_bytes()).hexdigest()==new['wasmSHA256']
assert b'/tmp/warzone-mobile-steering.json' in wasm.read_bytes()
with zipfile.ZipFile(q/'final114.apk') as z:
 assert z.read('assets/warzone/warzone2100.wasm')==wasm.read_bytes()
 with zipfile.ZipFile('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.113-Campaign-Build-Fixes-Test.apk') as prior:
  retained=['assets/warzone/warzone2100-towers-052.wasm','assets/multiplayer/warzone2100.wasm']
  for name in retained:assert z.read(name)==prior.read(name),name
result={'passed':True,'activePackageTablesRetained':True,'onlyThreeGameplayObjectsAndOutputChangedInActiveLinkRecipe':True,'steeringConsumerPresent':True,'wasmSHA256':new['wasmSHA256'],'exactAPKContainsLinkedEngine':True,'towersAndMultiplayerEnginesUnchanged':True,'recipeChanges':diff}
(q/'integrity.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
