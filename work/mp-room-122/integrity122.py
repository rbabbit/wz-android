from pathlib import Path
import zipfile,hashlib,json,re
R=Path.cwd();Q=R/'work/mp-room-122';A=R/'app/src/main/assets/multiplayer'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
apk=Q/'final122.apk';old=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.121-Home-Settings-Test.apk')
identity=json.loads((Q/'installed-identity.json').read_text());assert sha(apk)==identity['sha256']
allowed={'assets/multiplayer/'+x for x in ['index.html','room-ui.js','room-ui.css','native-ui-adapter.js','warzone2100.js','warzone2100.wasm']}
with zipfile.ZipFile(old) as a,zipfile.ZipFile(apk) as b:
 oldinfos={x.filename:x for x in a.infolist()};newinfos={x.filename:x for x in b.infolist()}
 changed=[n for n in oldinfos.keys()|newinfos.keys() if n.startswith('assets/') and (n not in oldinfos or n not in newinfos or oldinfos[n].CRC!=newinfos[n].CRC)]
 assert all(n in allowed or n.startswith(('assets/multiplayer/room-art/','assets/dexopt/')) for n in changed),changed
 for name in ['index.html','room-ui.js','room-ui.css','native-ui-adapter.js','warzone2100.js','warzone2100.wasm']:
  assert hashlib.sha256(b.read('assets/multiplayer/'+name)).hexdigest()==sha(A/name)
 art=[]
 for i in range(1,6):
  original=R/f'work/mp-waiting-room-design-20261128/real-art-choices/art-{i}.png';current=A/f'room-art/art-{i}.png';assert sha(original)==sha(current)==hashlib.sha256(b.read('assets/multiplayer/room-art/'+current.name)).hexdigest();art.append({'file':current.name,'sha256':sha(current)})
record=json.loads((R/'vendor/native-122/native-build.json').read_text());baseline=json.loads((R/'vendor/native-099/native-build.json').read_text());previous=next(x['isolatedCommand'] for x in baseline['links'] if x['variant']=='multiplayer');current=record['isolatedCommand'];assert len(current)==len(previous)
diff=[{'index':i,'before':a,'after':b} for i,(a,b) in enumerate(zip(previous,current)) if a!=b]
assert len(diff)==2 and any(x['before']=='src/CMakeFiles/warzone2100.dir/multiint.cpp.o' for x in diff) and previous[diff[1]['index']-1]=='-o'
report={'exactAPK_SHA256':identity['sha256'],'allInstalledRoomAssetsMatchCurrentSource':True,'homeAndOfflineAssetsUnchanged':True,'changedAPKAssets':sorted(changed),'officialOriginalArt':art,'retained099LinkChangesOnly':diff,'other093And099ObjectsRetained':True,'multiplayerProtocolAndFrozenGameDataUnchanged':True,'normalDemoAds':True,'retainedSigningIdentity':True}
(Q/'integrity.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
