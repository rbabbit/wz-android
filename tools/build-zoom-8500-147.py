"""8500 manual/pinch zoom with matching terrain and picking; retain every active game variant."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import runpy,json,re,hashlib
R=Path(__file__).resolve().parents[1];BASE=R/'vendor/native-health-menu-146';O=R/'vendor/native-zoom-8500-147';O.mkdir(exist_ok=True)
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'))
C={'offline':Path('/home/punkech/wz-blueprint-20261107'),'multiplayer':Path('/home/punkech/wz-mp-070')}
def once(s,a,b):
 if s.count(a)!=1:raise RuntimeError('Unexpected source anchor: '+a[:90])
 return s.replace(a,b,1)
EXTENT='''
static Vector2i mobileDisplayTiles(VISIBLE_XTILES, VISIBLE_YTILES);
Vector2i mobileCameraVisibleTiles()
{
    const float scale = std::max(1.f, std::min(1.7f, getViewDistance() / 5000.f));
    const int extent = std::min(128, std::max(VISIBLE_XTILES, (static_cast<int>(std::ceil(VISIBLE_XTILES * scale)) + 15) / 16 * 16));
    return Vector2i(extent, extent);
}
'''
def compile_family(family):
 cache=C[family];out=O/'source'/family;out.mkdir(parents=True,exist_ok=True)
 display=(cache/'source/src/display.cpp').read_text()
 display=once(display,'CLIP(target, MINDISTANCE, (!NETisReplay()) ? MAXDISTANCE : MAXDISTANCE_REPLAY);','CLIP(target, MINDISTANCE, 8500);')
 scene=(BASE/'source'/family/'display3d.cpp').read_text()
 decl='const Vector2i visibleTiles(VISIBLE_XTILES, VISIBLE_YTILES);'
 scene=once(scene,decl,'__LEGACY_VISIBLE_TILES_147__')
 scene=re.sub(r'\bvisibleTiles\b','mobileDisplayTiles',scene)
 scene=once(scene,'__LEGACY_VISIBLE_TILES_147__',decl+EXTENT)
 scene=once(scene,'tileScreenInfo[VISIBLE_YTILES + 1][VISIBLE_XTILES + 1]','tileScreenInfo[128 + 1][128 + 1]')
 scene=once(scene,'tileScreenVisible[VISIBLE_YTILES + 1][VISIBLE_XTILES + 1]','tileScreenVisible[128 + 1][128 + 1]')
 scene=once(scene,'void draw3DScene()\n{','void draw3DScene()\n{\n    mobileDisplayTiles = mobileCameraVisibleTiles();')
 terrain=(cache/'source/src/terrain.cpp').read_text()
 terrain=once(terrain,'#include "display3d.h"','#include "display3d.h"\nextern Vector2i mobileCameraVisibleTiles();')
 terrain=once(terrain,'static void updateLightMap(const LightMap& lightmap)\n{','static void updateLightMap(const LightMap& lightmap)\n{\n    const Vector2i cameraTiles = mobileCameraVisibleTiles();')
 for side in ['x','y']:
  for sign in ['-','+']:
   axis='playerX' if side=='x' else 'playerY'
   terrain=once(terrain,f'({axis} {sign} visibleTiles.{side} / 2)',f'({axis} {sign} cameraTiles.{side} / 2)')
 terrain=once(terrain,'static void cullTerrain()\n{','static void cullTerrain()\n{\n    const Vector2i cameraTiles = mobileCameraVisibleTiles();\n    terrainDistance = iHypot(cameraTiles.x / 2, cameraTiles.y / 2) + 4 + sectorSize / 2;')
 sources={'display.cpp':display,'display3d.cpp':scene,'terrain.cpp':terrain}
 if family=='multiplayer':
  q=(R/'vendor/native-093/source/multiplayer/src/quickjs_backend.cpp').read_text()
  if q.count('NETisReplay()?MAXDISTANCE_REPLAY:MAXDISTANCE')!=2:raise RuntimeError('Unexpected MP pinch clamps')
  q=q.replace('NETisReplay()?MAXDISTANCE_REPLAY:MAXDISTANCE','8500')
  sources['quickjs_backend.cpp']=q
 result={}
 for name,text in sources.items():
  p=out/name;unchanged=p.exists() and p.read_text()==text
  if not unchanged:p.write_text(text)
  obj=out/(name+'.o')
  _,cmd=H['compile_command'](cache,'src/'+name,p,obj)
  cmd[1:1]=['-iquote',str(BASE),'-iquote',str(R/'vendor/native-093/source/common'),'-iquote',str(R/'vendor/native-091/source/common'),'-iquote',str(R/'vendor/native-090/source/common')]
  if not (unchanged and obj.exists() and obj.stat().st_mtime>=p.stat().st_mtime):H['execute'](cmd,cache,H['environment'](cache),out/(name+'.log'))
  result[name]={'object':str(obj),'command':cmd};print('Compiled '+family+'/'+name,flush=True)
 return result
def link(variant,objects):
 family='multiplayer' if variant=='multiplayer' else 'offline';cache=C[family]
 old=json.loads((BASE/'raw'/variant/'build.json').read_text());cmd=old['isolatedCommand'][:]
 for name,record in objects[family].items():
  indexes=[i for i,x in enumerate(cmd) if x.endswith('/'+name+'.o')]
  if len(indexes)!=1:raise RuntimeError('Ambiguous native object '+name)
  cmd[indexes[0]]=record['object']
 out=O/'raw'/variant;out.mkdir(parents=True,exist_ok=True);cmd[cmd.index('-o')+1]=str(out/'warzone2100.html')
 H['execute'](cmd,cache,H['environment'](cache),out/'link.log')
 row={'variant':variant,'isolatedCommand':cmd,'zoomMaximum':8500,'pickingGrid':'64–112, allocation capped at 128','terrainFogAndFadeRetained':True,'baseline':str(BASE/'raw'/variant/'build.json'),'wasmSHA256':hashlib.sha256((out/'warzone2100.wasm').read_bytes()).hexdigest()}
 (out/'build.json').write_text(json.dumps(row,indent=2));print('Linked '+variant,flush=True);return row
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=2) as pool:objects=dict(zip(C,pool.map(compile_family,C)))
 with ThreadPoolExecutor(max_workers=2) as pool:links=list(pool.map(lambda v:link(v,objects),['shared','towers','multiplayer','maze']))
 (O/'native-build.json').write_text(json.dumps({'objects':objects,'links':links,'settingsLayoutUnchanged':True},indent=2))
