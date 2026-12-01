"""Scoped native model-derived placement fix; preserve the153 engine link recipes."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,runpy
R=Path(__file__).resolve().parents[1];O=R/'vendor/native-structure-clearance-154'
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'))
C={'offline':Path('/home/punkech/wz-blueprint-20261107'),'multiplayer':Path('/home/punkech/wz-mp-070')}
def compile_family(family):
 cache=C[family];out=O/'source'/family;out.mkdir(parents=True,exist_ok=True)
 s=(cache/'source/src/structure.cpp').read_text()
 anchor='bool isBlueprintTooClose(STRUCTURE_STATS const *stats1, Vector2i pos1, uint16_t dir1, STRUCTURE_STATS const *stats2, Vector2i pos2, uint16_t dir2)'
 assert s.count(anchor)==1
 s=s.replace(anchor,'#include "structure-model-clearance-154.h"\n\n'+anchor,1)
 anchor='return dist < minDist;';assert s.count(anchor)==1
 s=s.replace(anchor,'return dist < minDist || structureModelsTooClose154(stats1,pos1,dir1,stats2,pos2,dir2);',1)
 anchor='STRUCTURE_STATS *psBuilding = castStructureStats(psStats);\n\tDROID_TEMPLATE *psTemplate = castDroidTemplate(psStats);'
 assert s.count(anchor)==1
 s=s.replace(anchor,anchor+'\n\tif (psBuilding && !structureModelSiteClear154(psBuilding,pos,direction,player)) return false;',1)
 sources={'structure.cpp':s}
 s=(R/'vendor/native-defence-scale-148/source'/family/'display3d.cpp').read_text()
 anchor='modelMatrix *= glm::scale(glm::vec3(2.f));';assert s.count(anchor)==1
 s=s.replace(anchor,'modelMatrix *= glm::scale(glm::vec3(float(structureDefenceModelScale154)));',1)
 s='#include "structure-model-scale-154.h"\n'+s;sources['display3d.cpp']=s
 if family=='multiplayer':
  s=(R/'vendor/native-unit-controls-150/source/multiplayer/quickjs_backend.cpp').read_text()
  anchor='"warzone-towers-demolition-intent.json"};';assert s.count(anchor)==1
  sources['quickjs_backend.cpp']=s.replace(anchor,'"warzone-towers-demolition-intent.json","structure-model-clearance-154.json"};',1)
 result={}
 for name,source in sources.items():
  p=out/name;obj=out/(name+'.o')
  unchanged=p.exists() and p.read_text()==source
  p.write_text(source)
  _,cmd=H['compile_command'](cache,'src/'+name,p,obj)
  cmd[1:1]=['-iquote',str(O),'-iquote',str(R/'vendor/native-health-menu-146'),'-iquote',str(R/'vendor/native-090/source/common')]
  if name=='quickjs_backend.cpp':
   cmd[1:1]=sum((['-iquote',str(R/x)]for x in ['vendor/native-093/source/common','vendor/native-091/source/common','vendor/native-patrol/source']),[])
  headerTime=max(p.stat().st_mtime for p in O.glob('*.h'))
  if not unchanged or not obj.exists() or obj.stat().st_mtime<headerTime:
   H['execute'](cmd,cache,H['environment'](cache),out/(name+'.log'))
  result[name]=str(obj)
  print('Compiled '+family+'/'+name,flush=True)
 return result
def link(v,objects):
 family='multiplayer' if v=='multiplayer' else 'offline';out=O/'raw'/v;out.mkdir(parents=True,exist_ok=True)
 base=R/'vendor/native-build-grid-153/raw'/v/'build.json';cmd=json.loads(base.read_text())['isolatedCommand'][:]
 changes=[]
 for name,obj in objects[family].items():
  ids=[i for i,x in enumerate(cmd) if x.endswith('/'+name+'.o')];assert len(ids)==1
  i=ids[0];changes.append({'before':cmd[i],'after':obj});cmd[i]=obj
 cmd[cmd.index('-o')+1]=str(out/'warzone2100.html')
 H['execute'](cmd,C[family],H['environment'](C[family]),out/'link.log')
 (out/'build.json').write_text(json.dumps({'isolatedCommand':cmd,'baseline':str(base),'changes':changes},indent=2));print('Linked '+v,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=2) as pool:objects=dict(zip(C,pool.map(compile_family,C)))
 with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(lambda v:link(v,objects),['shared','towers','multiplayer','maze']))
