"""Retain 145 unit scales and every engine's gameplay; change top health display only."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import runpy,json,hashlib
R=Path(__file__).resolve().parents[1];O=R/'vendor/native-health-menu-146';BASE=R/'vendor/native-unit-visuals-145'
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'))
C={'offline':Path('/home/punkech/wz-blueprint-20261107'),'multiplayer':Path('/home/punkech/wz-mp-070')}
STATE=r'''
struct MobileHealthState { uint32_t id = 0, seen = 0; MobileHealthPulse pulse; };
static std::unordered_map<const DROID *, MobileHealthState> mobileHealthStates;
static bool mobileHealthBarsAlways()
{
    static bool loaded = false, value = false;
    static uint32_t checked = 0;
    if (!loaded || uint32_t(realTime - checked) >= 200) {
        loaded = true; checked = realTime;
        if (FILE *file = fopen("/tmp/warzone-health-bars-always", "r")) {
            value = fgetc(file) == '1'; fclose(file);
        }
    }
    return value;
}
static void mobileObserveUnitHealth(DROID *d)
{
    static uint32_t lastClock = 0, lastGame = 0, sweep = 0;
    if (realTime < lastClock || gameTime < lastGame) mobileHealthStates.clear();
    lastClock = realTime; lastGame = gameTime;
    if (uint32_t(realTime - sweep) >= 5000) {
        sweep = realTime;
        for (auto it = mobileHealthStates.begin(); it != mobileHealthStates.end();) {
            if (uint32_t(realTime - it->second.seen) > 10000) it = mobileHealthStates.erase(it);
            else ++it;
        }
    }
    if (!d->originalBody) return;
    auto &state = mobileHealthStates[d];
    if (state.id != d->id) { state = MobileHealthState{}; state.id = d->id; }
    state.seen = realTime;
    state.pulse.observe(MobileHealthPulse::band(d->body, d->originalBody), realTime);
}
static bool mobileHealthPulseVisible(DROID *d)
{
    auto it = mobileHealthStates.find(d);
    return it != mobileHealthStates.end() && it->second.id == d->id && it->second.pulse.visible(realTime);
}
'''
def once(s,a,b):
 if s.count(a)!=1:raise RuntimeError('Unexpected retained renderer anchor: '+a[:70])
 return s.replace(a,b,1)
def compile_family(family):
 out=O/'source'/family;out.mkdir(parents=True,exist_ok=True);cache=C[family]
 s=(BASE/'source'/family/'display3d.cpp').read_text()
 s=once(s,'extern float mobileUnitVisualScale();','extern float mobileUnitVisualScale();\n#include <unordered_map>\n#include "mobile-health-pulse.h"')
 s=once(s,'class BatchedObjectStatusRenderer\n{',STATE+'\nclass BatchedObjectStatusRenderer\n{')
 s=once(s,'if (psDroid->body < psDroid->originalBody || bDrawAll ||','if (mobileHealthBarsAlways() || psDroid->body < psDroid->originalBody || bDrawAll ||')
 s=once(s,'    if (!d->selected && d->body >= d->originalBody) return;','    if (!mobileHealthBarsAlways() && !mobileHealthPulseVisible(d)) return;')
 s=once(s,'const PIELIGHT colour = fraction > .66f ? WZCOL_HEALTH_HIGH : fraction > .33f ? WZCOL_HEALTH_MEDIUM : WZCOL_HEALTH_LOW;', 'const unsigned band = MobileHealthPulse::band(d->body, d->originalBody);\n    const PIELIGHT colour = band == 0 ? WZCOL_HEALTH_HIGH : band == 1 ? WZCOL_HEALTH_MEDIUM : WZCOL_HEALTH_LOW;')
 s=once(s,'psDroid->sDisplay.screenR = static_cast<UDWORD>(radius * mobileUnitVisualScale());','psDroid->sDisplay.screenR = static_cast<UDWORD>(radius * mobileUnitVisualScale());\n\tmobileObserveUnitHealth(psDroid);')
 p=out/'display3d.cpp';p.write_text(s);obj=out/'display3d.cpp.o'
 _,cmd=H['compile_command'](cache,'src/display3d.cpp',p,obj)
 cmd[1:1]=['-iquote',str(O),'-iquote',str(R/'vendor/native-090/source/common')]
 H['execute'](cmd,cache,H['environment'](cache),out/'compile.log')
 print('Compiled health display: '+family,flush=True)
 return {'family':family,'source':str(p),'isolatedCommand':cmd}
def link(variant):
 family='multiplayer' if variant=='multiplayer' else 'offline';cache=C[family]
 record=json.loads((BASE/'raw'/variant/'build.json').read_text());cmd=record['isolatedCommand'][:]
 matches=[i for i,x in enumerate(cmd) if x.endswith('/display3d.cpp.o')]
 if len(matches)!=1:raise RuntimeError('Ambiguous retained renderer')
 cmd[matches[0]]=str(O/'source'/family/'display3d.cpp.o')
 out=O/'raw'/variant;out.mkdir(parents=True,exist_ok=True);cmd[cmd.index('-o')+1]=str(out/'warzone2100.html')
 H['execute'](cmd,cache,H['environment'](cache),out/'link.log')
 row={'variant':variant,'isolatedCommand':cmd,'wasmSHA256':hashlib.sha256((out/'warzone2100.wasm').read_bytes()).hexdigest(),'retainedBaseline':str(BASE/'raw'/variant/'build.json')}
 (out/'build.json').write_text(json.dumps(row,indent=2));print('Linked '+variant,flush=True);return row
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=2) as pool:compiled=list(pool.map(compile_family,C))
 with ThreadPoolExecutor(max_workers=2) as pool:linked=list(pool.map(link,['shared','towers','multiplayer','maze']))
 (O/'native-build.json').write_text(json.dumps({'compiles':compiled,'links':linked,'unitScaleAndGameplayObjectsRetained':True,'weaponReloadCodeUnchanged':True},indent=2))
