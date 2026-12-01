"""Read-only research details and native lab thumbnails; retain every151 link input."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,runpy
R=Path(__file__).resolve().parents[1];O=R/'vendor/native-build-grid-153';O.mkdir(exist_ok=True)
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'))
C={'offline':Path('/home/punkech/wz-blueprint-20261107'),'multiplayer':Path('/home/punkech/wz-mp-070')}
def compile_one(name):
 family='multiplayer' if name=='multiplayer' else 'offline';cache=C[family];out=O/'source'/name;out.mkdir(parents=True,exist_ok=True)
 source=(R/'vendor/native-research-152/source'/name/'component.cpp').read_text().replace('"mobile-research-preview.h"','"mobile-build-preview.h"')
 p=out/'component.cpp';obj=out/'component.cpp.o';p.write_text(source)
 _,cmd=H['compile_command'](cache,'src/component.cpp',p,obj)
 cmd[1:1]=['-iquote',str(O)]
 H['execute'](cmd,cache,H['environment'](cache),out/'component.log')
 print('Compiled '+name,flush=True);return str(obj)
def link(v,objects):
 family='multiplayer' if v=='multiplayer' else 'offline';out=O/'raw'/v;out.mkdir(parents=True,exist_ok=True)
 base=R/'vendor/native-research-152/raw'/v/'build.json';cmd=json.loads(base.read_text())['isolatedCommand'][:]
 group='campaign' if v=='campaign' else 'multiplayer' if v=='multiplayer' else 'shared'
 ids=[i for i,x in enumerate(cmd) if x.endswith('/component.cpp.o')];assert len(ids)==1;cmd[ids[0]]=objects[group]
 cmd[cmd.index('-o')+1]=str(out/'warzone2100.html')
 H['execute'](cmd,C[family],H['environment'](C[family]),out/'link.log')
 (out/'build.json').write_text(json.dumps({'isolatedCommand':cmd,'baseline':str(base),'researchDetails':'native getTip fields; no gameplay mutations'},indent=2));print('Linked '+v,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=2)as pool:objects=dict(zip(['shared','multiplayer','campaign'],pool.map(compile_one,['shared','multiplayer','campaign'])))
 with ThreadPoolExecutor(max_workers=2)as pool:list(pool.map(lambda v:link(v,objects),['shared','towers','multiplayer','maze','campaign']))
