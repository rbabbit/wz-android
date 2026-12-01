"""Fixed 2x combat-defence visuals, preserving production structures and all game state."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,runpy,hashlib
R=Path(__file__).resolve().parents[1];B=R/'vendor/native-zoom-8500-147';O=R/'vendor/native-defence-scale-148';O.mkdir(exist_ok=True)
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'))
C={'offline':Path('/home/punkech/wz-blueprint-20261107'),'multiplayer':Path('/home/punkech/wz-mp-070')}
def compile_family(family):
 out=O/'source'/family;out.mkdir(parents=True,exist_ok=True)
 s=(B/'source'/family/'display3d.cpp').read_text()
 start=s.index('void renderStructure(STRUCTURE *psStructure, const glm::mat4 &viewMatrix, const glm::mat4 &perspectiveViewMatrix)\n{')
 end=s.index('void renderDeliveryPoint(',start)
 anchor='glm::mat4 modelMatrix = glm::translate(glm::vec3(dv)) * glm::rotate(UNDEG(-psStructure->rot.direction), glm::vec3(0.f, 1.f, 0.f));'
 part=s[start:end]
 if part.count(anchor)!=1:raise RuntimeError('Unexpected structure render transform')
 part=part.replace(anchor,anchor+'''
    // Fixed display-only scale; native type identity excludes factories/labs/power.
    // The same matrix carries the defence body, attachments, turret and muzzle flash.
    if (psStructure->pStructureType->type == REF_DEFENSE)
        modelMatrix *= glm::scale(glm::vec3(2.f));
''',1)
 s=s[:start]+part+s[end:]
 p=out/'display3d.cpp';p.write_text(s);obj=out/'display3d.cpp.o'
 _,cmd=H['compile_command'](C[family],'src/display3d.cpp',p,obj)
 cmd[1:1]=['-iquote',str(R/'vendor/native-health-menu-146'),'-iquote',str(R/'vendor/native-090/source/common')]
 H['execute'](cmd,C[family],H['environment'](C[family]),out/'compile.log')
 print('Compiled fixed defence scale: '+family,flush=True)
 return {'source':str(p),'command':cmd,'object':str(obj)}
def link(variant):
 family='multiplayer' if variant=='multiplayer' else 'offline';out=O/'raw'/variant;out.mkdir(parents=True,exist_ok=True)
 baseline=json.loads((B/'raw'/variant/'build.json').read_text());cmd=baseline['isolatedCommand'][:]
 positions=[i for i,x in enumerate(cmd) if x.endswith('/display3d.cpp.o')]
 if len(positions)!=1:raise RuntimeError('Unexpected retained display object')
 cmd[positions[0]]=str(O/'source'/family/'display3d.cpp.o');cmd[cmd.index('-o')+1]=str(out/'warzone2100.html')
 H['execute'](cmd,C[family],H['environment'](C[family]),out/'link.log')
 row={'variant':variant,'isolatedCommand':cmd,'baseline':str(B/'raw'/variant/'build.json'),'defenceVisualScale':2,'scope':'REF_DEFENSE only; game footprints/stats unchanged','retainedZoomMaximum':8500,'wasmSHA256':hashlib.sha256((out/'warzone2100.wasm').read_bytes()).hexdigest()}
 (out/'build.json').write_text(json.dumps(row,indent=2));print('Linked '+variant,flush=True);return row
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=2) as pool:objects=dict(zip(C,pool.map(compile_family,C)))
 with ThreadPoolExecutor(max_workers=2) as pool:links=list(pool.map(link,['shared','towers','multiplayer','maze']))
 (O/'native-build.json').write_text(json.dumps({'objects':objects,'links':links,'settingsRedesignNotImplemented':True},indent=2))
