"""Cap trucks and add independent defence1–5x; retain all active gameplay inputs."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,runpy
R=Path(__file__).resolve().parents[1];O=R/'vendor/native-truck-size-157';O.mkdir(exist_ok=True)
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'))
C={'offline':Path('/home/punkech/wz-blueprint-20261107'),'multiplayer':Path('/home/punkech/wz-mp-070')}

def compile_family(family):
 out=O/'source'/family;out.mkdir(parents=True,exist_ok=True);cache=C[family]
 group='multiplayer' if family=='multiplayer' else 'shared'
 component=(R/'vendor/native-build-grid-153/source'/group/'component.cpp').read_text()
 anchor='void displayComponentObject(DROID *psDroid, const glm::mat4 &viewMatrix, const glm::mat4 &perspectiveViewMatrix)'
 helper='''// Construction trucks retain native1x at level1 and never exceed1.5x.
// Use native droid identity, including all truck bodies/propulsions/owners.
float mobileDroidVisualScale157(const DROID *droid)
{
    const float scale = mobileUnitVisualScale();
    return droid && droid->droidType == DROID_CONSTRUCT ? std::min(scale, 1.5f) : scale;
}

'''
 assert component.count(anchor)==1
 component=component.replace(anchor,helper+anchor,1)
 anchor='modelMatrix *= glm::scale(glm::vec3(mobileUnitVisualScale()));'
 assert component.count(anchor)==1
 component=component.replace(anchor,'modelMatrix *= glm::scale(glm::vec3(mobileDroidVisualScale157(psDroid)));',1)
 display=(R/'vendor/native-structure-clearance-154/source'/family/'display3d.cpp').read_text()
 anchor='extern float mobileUnitVisualScale();';assert display.count(anchor)==1
 display=display.replace(anchor,'struct DROID;\nextern float mobileDroidVisualScale157(const DROID *droid);',1)
 anchor='radius * mobileUnitVisualScale()';assert display.count(anchor)==1
 display=display.replace(anchor,'radius * mobileDroidVisualScale157(psDroid)',1)
 display=display.replace('float(structureDefenceModelScale154)','float(mobileDefenceVisualScale157())')
 structure=(R/'vendor/native-structure-clearance-154/source'/family/'structure.cpp').read_text()
 objects={}
 for name,source in [('component.cpp',component),('display3d.cpp',display),('structure.cpp',structure)]:
  p=out/name;obj=out/(name+'.o');unchanged=p.exists()and p.read_text()==source;p.write_text(source)
  _,cmd=H['compile_command'](cache,'src/'+name,p,obj)
  cmd[1:1]=sum((['-iquote',str(R/x)]for x in ['vendor/native-truck-size-157','vendor/native-build-grid-153','vendor/native-structure-clearance-154','vendor/native-health-menu-146','vendor/native-090/source/common']),[])
  if not unchanged or not obj.exists()or(name!='component.cpp'and obj.stat().st_mtime<max(p.stat().st_mtime for p in O.glob('*.h'))):
   H['execute'](cmd,cache,H['environment'](cache),out/(name+'.log'))
  objects[name]=str(obj)
  print('Compiled '+family+'/'+name,flush=True)
 return objects

def compile_campaign():
 cache=C['offline'];out=O/'source/campaign';out.mkdir(parents=True,exist_ok=True)
 display=(R/'vendor/native-090/source/offline/src/display3d.cpp').read_text()
 start=display.index('void renderStructure(STRUCTURE *psStructure,');end=display.index('void renderDeliveryPoint(',start)
 anchor='glm::mat4 modelMatrix = glm::translate(glm::vec3(dv)) * glm::rotate(UNDEG(-psStructure->rot.direction), glm::vec3(0.f, 1.f, 0.f));'
 part=display[start:end];assert part.count(anchor)==1
 part=part.replace(anchor,anchor+'\n\tif (psStructure->pStructureType->type == REF_DEFENSE)\n\t\tmodelMatrix *= glm::scale(glm::vec3(float(mobileDefenceVisualScale157())));',1)
 display='#include "structure-model-scale-154.h"\n'+display[:start]+part+display[end:]
 p=out/'display3d.cpp';obj=out/'display3d.cpp.o';p.write_text(display)
 _,cmd=H['compile_command'](cache,'src/display3d.cpp',p,obj)
 cmd[1:1]=['-iquote',str(O),'-iquote',str(R/'vendor/native-090/source/common')]
 H['execute'](cmd,cache,H['environment'](cache),out/'display3d.cpp.log');print('Compiled Campaign defence display; stock unit scaling retained',flush=True)
 return str(obj)

def link(variant,objects):
 family='multiplayer' if variant=='multiplayer' else 'offline';out=O/'raw'/variant;out.mkdir(parents=True,exist_ok=True)
 baseline=R/('vendor/native-build-grid-153/raw/campaign/build.json'if variant=='campaign'else'vendor/native-structure-clearance-154/raw/'+variant+'/build.json');cmd=json.loads(baseline.read_text())['isolatedCommand'][:];changes=[]
 replacements=objects[family]if variant!='campaign'else{'display3d.cpp':objects['campaign'],'structure.cpp':objects['offline']['structure.cpp']}
 for name,obj in replacements.items():
  ids=[i for i,s in enumerate(cmd)if s.endswith('/'+name+'.o')];assert len(ids)==1
  i=ids[0];changes.append({'before':cmd[i],'after':obj});cmd[i]=obj
 cmd[cmd.index('-o')+1]=str(out/'warzone2100.html')
 H['execute'](cmd,C[family],H['environment'](C[family]),out/'link.log')
 (out/'build.json').write_text(json.dumps({'isolatedCommand':cmd,'baseline':str(baseline),'changes':changes,'scope':'Truck display cap and defence display/offline placement spacing. Network simulation clearance retains fixed2x. Unit stats/orders/collision unchanged.'},indent=2))
 print('Linked '+variant,flush=True)

if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=2)as pool:objects=dict(zip(C,pool.map(compile_family,C)))
 objects['campaign']=compile_campaign()
 with ThreadPoolExecutor(max_workers=2)as pool:list(pool.map(lambda v:link(v,objects),['shared','towers','multiplayer','maze','campaign']))
