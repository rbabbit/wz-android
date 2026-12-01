"""Rendering-only size and compact health bars, retaining each active native link."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,runpy,hashlib
R=Path(__file__).resolve().parents[1];O=R/'vendor/native-unit-visuals-145';O.mkdir(exist_ok=True)
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'))
C={'offline':Path('/home/punkech/wz-blueprint-20261107'),'multiplayer':Path('/home/punkech/wz-mp-070')}

def replace(s,a,b):
 if s.count(a)!=1:raise RuntimeError('Unexpected native anchor '+a[:90])
 return s.replace(a,b,1)

def replace_function(s,start,body):
 a=s.index(start+'\n{');b=s.index('{',a);n=b+1;depth=1
 while depth:
  if s[n]=='{':depth+=1
  elif s[n]=='}':depth-=1
  n+=1
 return s[:b]+'{\n'+body+'\n}'+s[n:]

HEALTH=r'''
static void mobileCompactUnitHealth(DROID *d, BatchedMultiRectRenderer& renderer, size_t group)
{
    if (!d->selected && d->body >= d->originalBody) return;
    if (!d->originalBody) return;
    const int width = 36;
    const int left = d->sDisplay.screenX - width / 2;
    const int top = d->sDisplay.screenY - static_cast<int>(d->sDisplay.screenR) - 7;
    const float fraction = std::max(0.f, std::min(1.f, static_cast<float>(d->body) / d->originalBody));
    const PIELIGHT colour = fraction > .66f ? WZCOL_HEALTH_HIGH : fraction > .33f ? WZCOL_HEALTH_MEDIUM : WZCOL_HEALTH_LOW;
    renderer.addRect(PIERECT_DrawRequest(left-1, top-1, left+width+1, top+4, WZCOL_RELOAD_BACKGROUND), group);
    renderer.addRect(PIERECT_DrawRequest(left, top, left+static_cast<int>(width*fraction), top+3, colour), group);
    const int maxShield = droidGetMaxShieldPoints(d);
    if (d->shieldPoints > 0 && maxShield > 0) {
        const float shield = std::min(1.f, static_cast<float>(d->shieldPoints) / maxShield);
        renderer.addRect(PIERECT_DrawRequest(left, top+5, left+static_cast<int>(width*shield), top+7, WZCOL_LBLUE), group);
    }
}
'''

def compile_family(family):
 cache=C[family];out=O/'source'/family;out.mkdir(parents=True,exist_ok=True)
 component=(cache/'source/src/component.cpp').read_text()
 helper=r'''
// Client-local preference read after launch preparation; no stats or game-state writes.
float mobileUnitVisualScale()
{
    static const float scale = []() {
        int value = 3;
        if (FILE *file = fopen("/tmp/warzone-unit-visual-scale", "r")) {
            if (fscanf(file, "%d", &value) != 1) value = 3;
            fclose(file);
        }
        return static_cast<float>(std::max(1, std::min(5, value)));
    }();
    return scale;
}
'''
 component=replace(component,'void displayComponentObject(DROID *psDroid, const glm::mat4 &viewMatrix, const glm::mat4 &perspectiveViewMatrix)',helper+'\nvoid displayComponentObject(DROID *psDroid, const glm::mat4 &viewMatrix, const glm::mat4 &perspectiveViewMatrix)')
 component=replace(component,'\t// now check if the projected circle is within the screen boundaries','\tmodelMatrix *= glm::scale(glm::vec3(mobileUnitVisualScale()));\n\n\t// now check if the projected circle is within the screen boundaries')
 display=(R/f'vendor/native-090/source/{family}/src/display3d.cpp').read_text()
 display=replace(display,'#include "lib/framework/frame.h"','#include "lib/framework/frame.h"\nextern float mobileUnitVisualScale();')
 display=replace(display,'psDroid->sDisplay.screenR = static_cast<UDWORD>(radius);','psDroid->sDisplay.screenR = static_cast<UDWORD>(radius * mobileUnitVisualScale());')
 display=replace(display,'if (bDrawAll ||','if (psDroid->body < psDroid->originalBody || bDrawAll ||')
 start='static void queueDroidPowerBarsRects(DROID *psDroid, bool /* drawBox */, BatchedMultiRectRenderer& batchedMultiRectRenderer, size_t rectGroup)'
 display=replace_function(display,start,'    mobileCompactUnitHealth(psDroid, batchedMultiRectRenderer, rectGroup);')
 display=replace(display,start+'\n{',HEALTH+'\n'+start+'\n{')
 display=replace_function(display,'static void queueDroidEnemyHealthBarsRects(DROID *psDroid, BatchedMultiRectRenderer& batchedMultiRectRenderer, size_t rectGroup)','    mobileCompactUnitHealth(psDroid, batchedMultiRectRenderer, rectGroup);')
 results=[]
 for name,s in [('component.cpp',component),('display3d.cpp',display)]:
  p=out/name;p.write_text(s);obj=out/(name+'.o')
  _,cmd=H['compile_command'](cache,'src/'+name,p,obj)
  cmd[1:1]=['-iquote',str(R/'vendor/native-090/source/common')]
  H['execute'](cmd,cache,H['environment'](cache),out/(name+'.log'))
  results.append({'source':str(p),'command':cmd,'object':str(obj)})
 print('Compiled local unit visuals: '+family,flush=True)
 return results

if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=2) as pool:compiled=dict(zip(C,pool.map(compile_family,C)))
 recipes={
  'shared':json.loads((R/'vendor/native-steering-114/raw/shared/steering-build.json').read_text()),
  'towers':next(x for x in json.loads((R/'vendor/native-099/native-build.json').read_text())['links'] if x['variant']=='towers'),
  'multiplayer':json.loads((R/'vendor/native-129/native-build.json').read_text()),
 }
 rows=[]
 for variant,recipe in recipes.items():
  family='multiplayer' if variant=='multiplayer' else 'offline';cache=C[family]
  out=O/'raw'/variant;out.mkdir(parents=True,exist_ok=True)
  cmd=list(recipe['isolatedCommand'])
  for name in ['component.cpp','display3d.cpp']:
   matches=[i for i,x in enumerate(cmd) if x.endswith('/'+name+'.o')]
   if len(matches)!=1:raise RuntimeError('Ambiguous active object '+name)
   cmd[matches[0]]=str(O/'source'/family/(name+'.o'))
  cmd[cmd.index('-o')+1]=str(out/'warzone2100.html')
  H['execute'](cmd,cache,H['environment'](cache),out/'link.log')
  rows.append({'variant':variant,'isolatedCommand':cmd,'wasmSHA256':hashlib.sha256((out/'warzone2100.wasm').read_bytes()).hexdigest()})
  (out/'build.json').write_text(json.dumps(rows[-1],indent=2));print('Linked '+variant,flush=True)
 (O/'native-build.json').write_text(json.dumps({'compiled':compiled,'links':rows,'presentationOnly':True},indent=2))
