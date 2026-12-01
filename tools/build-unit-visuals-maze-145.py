"""Preserve Maze's exact 400-tile/convoy engine; replace rendering objects only."""
from pathlib import Path
import runpy,json,hashlib
R=Path(__file__).resolve().parents[1];O=R/'vendor/native-unit-visuals-145'
C=Path('/home/punkech/wz-blueprint-20261107')
WORLD=Path('/mnt/c/timerApp/world-of-warzone-400-test/native')
OLD=Path('/mnt/c/timerApp/releases/maze-09983-qa/native/src')
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'))
out=O/'raw/maze';out.mkdir(parents=True,exist_ok=True)
objects=R/'vendor/native-093/objects'
replacements={H['target']('src/'+name):base/file for name,base,file in [
 ('atmos.cpp',WORLD,'atmos.cpp.o'),('visibility.cpp',WORLD,'visibility.cpp.o'),('map.cpp',WORLD,'runtime-map.cpp.o'),
 ('hci.cpp',objects,'towers/hci.cpp.o'),('order.cpp',objects,'offline/order.cpp.o'),('keybind.cpp',objects,'offline/keybind.cpp.o'),
 ('display3d.cpp',objects,'inherited/offline/display3d.cpp.o'),('spectatorwidgets.cpp',objects,'inherited/offline/spectatorwidgets.cpp.o'),
 ('move.cpp',OLD,'move.cpp.o'),('quickjs_backend.cpp',OLD,'quickjs_backend.cpp.o')]}
_,link,_=H['link_command'](C,replacements,out)
link=[str(WORLD/'libwzmaplib.a') if x=='lib/wzmaplib/libwzmaplib.a' else x for x in link]
env=H['environment'](C)
control=O/'maze-baseline';control.mkdir(exist_ok=True)
link[link.index('-o')+1]=str(control/'warzone2100.html')
H['execute'](link,C,env,control/'link.log')
sha=hashlib.sha256((control/'warzone2100.wasm').read_bytes()).hexdigest()
if sha!='c620520473c9565342c0a1cdb7565f736fd64ac675dbbf59bfaa7dcab94e4765':
 raise RuntimeError('Maze baseline differs; refusing to substitute an engine: '+sha)
print('Maze original engine reproduced byte-for-byte.',flush=True)
for name in ['component.cpp','display3d.cpp']:
 matches=[i for i,x in enumerate(link) if x.endswith('/'+name+'.o')]
 if len(matches)!=1:raise RuntimeError('Unexpected Maze renderer object')
 link[matches[0]]=str(O/'source/offline'/(name+'.o'))
link[link.index('-o')+1]=str(out/'warzone2100.html')
H['execute'](link,C,env,out/'link.log')
(out/'build.json').write_text(json.dumps({'variant':'maze','isolatedCommand':link,'baselineByteIdentical':True,'baselineSHA256':sha,'wasmSHA256':hashlib.sha256((out/'warzone2100.wasm').read_bytes()).hexdigest()},indent=2))
print('Linked Maze size preference; 400-tile map and convoy movement retained.',flush=True)
