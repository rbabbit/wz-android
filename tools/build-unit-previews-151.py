"""Native template previews, retaining each150 variant's gameplay/rendering lineage."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,runpy
R=Path(__file__).resolve().parents[1];O=R/'vendor/native-unit-previews-151';O.mkdir(exist_ok=True)
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'))
C={'offline':Path('/home/punkech/wz-blueprint-20261107'),'multiplayer':Path('/home/punkech/wz-mp-070')}
def compile_one(name):
 family='multiplayer' if name=='multiplayer' else 'offline';cache=C[family];out=O/'source'/name;out.mkdir(parents=True,exist_ok=True)
 component=(cache/'source/src/component.cpp').read_text() if name=='campaign' else (R/'vendor/native-unit-visuals-145/source'/family/'component.cpp').read_text()
 component+='\n#include "mobile-unit-preview.h"\n'
 if name in ['shared','campaign']:hci=(R/'vendor/native-unit-controls-150/source/shared/hci.cpp').read_text()
 elif name=='multiplayer':hci=(cache/'source/src/hci.cpp').read_text()
 else:hci=(R/'vendor/native-unit-controls-150/source/towers/hci.cpp').read_text()
 anchor='INT_RETVAL intRunWidgets()\n{';assert hci.count(anchor)==1
 hci=hci.replace(anchor,'extern void mobileUnitPreviewFrame151();\n'+anchor+'\n    mobileUnitPreviewFrame151();',1)
 records={}
 for filename,source in [('component.cpp',component),('hci.cpp',hci)]:
  # Campaign and shared have the same matched hci; towers share the enlarged component.
  if (name=='campaign' and filename=='hci.cpp')or(name=='towers' and filename=='component.cpp'):continue
  p=out/filename;obj=out/(filename+'.o');unchanged=p.exists()and p.read_text()==source
  if not unchanged:p.write_text(source)
  _,cmd=H['compile_command'](cache,'src/'+filename,p,obj)
  cmd[1:1]=sum((['-iquote',str(R/x)] for x in ['vendor/native-unit-previews-151','vendor/native-093/source/common','vendor/native-091/source/common','vendor/native-090/source/common','vendor/native-patrol/source']),[])
  if not(unchanged and obj.exists()and obj.stat().st_mtime>=max(p.stat().st_mtime,(O/'mobile-unit-preview.h').stat().st_mtime)):
   H['execute'](cmd,cache,H['environment'](cache),out/(filename+'.log'))
  records[filename]=str(obj);print('Compiled '+name+'/'+filename,flush=True)
 return records
def link(v,objects):
 family='multiplayer' if v=='multiplayer' else 'offline';out=O/'raw'/v;out.mkdir(parents=True,exist_ok=True)
 base=R/'vendor/native-unit-controls-150/raw'/v/'build.json';cmd=json.loads(base.read_text())['isolatedCommand'][:]
 for filename in ['component.cpp','hci.cpp']:
  group='campaign' if v=='campaign'and filename=='component.cpp' else 'multiplayer' if v=='multiplayer' else 'towers' if v in ['towers','maze']and filename=='hci.cpp' else 'shared'
  ids=[i for i,x in enumerate(cmd) if x.endswith('/'+filename+'.o')];assert len(ids)==1;cmd[ids[0]]=objects[group][filename]
 cmd[cmd.index('-o')+1]=str(out/'warzone2100.html')
 H['execute'](cmd,C[family],H['environment'](C[family]),out/'link.log')
 (out/'build.json').write_text(json.dumps({'isolatedCommand':cmd,'baseline':str(base),'nativeTemplateRenderer':'displayComponentButtonTemplate'},indent=2));print('Linked '+v,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=2)as pool:objects=dict(zip(['shared','towers','multiplayer','campaign'],pool.map(compile_one,['shared','towers','multiplayer','campaign'])))
 with ThreadPoolExecutor(max_workers=2)as pool:list(pool.map(lambda v:link(v,objects),['shared','towers','multiplayer','maze','campaign']))
