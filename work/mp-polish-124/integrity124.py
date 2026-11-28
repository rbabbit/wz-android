from pathlib import Path
import zipfile,hashlib,json
R=Path.cwd();Q=R/'work/mp-polish-124';base=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.123-Maze-Intelligence-Fix-Test.apk');final=Q/'final124.apk'
def sha(b):return hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(base) as a,zipfile.ZipFile(final) as b:
 changed=[n for n in a.namelist() if n.startswith('assets/') and n in b.namelist() and a.getinfo(n).CRC!=b.getinfo(n).CRC]
 added=[n for n in b.namelist() if n.startswith('assets/') and n not in a.namelist()]
 assert not any(n.endswith('.wasm') or n.endswith('.data') or n.endswith('warzone2100.js') for n in changed)
record={'changedAssets':changed,'addedAssets':added,'nativeAndMediaUnchanged':True,'homeSourceUnchanged':sha((R/'app/src/main/java/com/rbabbit/blocknight/warzone/HomeLayout087.java').read_bytes())==json.loads((Q/'scope.json').read_text())['homeSHA']}
assert record['homeSourceUnchanged'];(Q/'asset-integrity.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2))
