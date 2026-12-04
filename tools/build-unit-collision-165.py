"""Reuse native movement collision/avoidance with the existing offline visual size."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import runpy,json,shlex,hashlib
R=Path(__file__).resolve().parents[1];O=R/'vendor/native-unit-collision-165';O.mkdir(exist_ok=True)
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'));C=Path('/home/punkech/wz-blueprint-20261107')

def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b,1)

POLICY=r'''
// Existing local display preference; native online simulations must never read it.
extern float mobileUnitVisualScale();
extern float mobileDroidVisualScale157(const DROID *droid);
static int mobileGroundUnitHalfScale165(const DROID *droid)
{
    if (!droid || NetPlay.bComms || droid->isFlying() || droid->isTransporter()) return 2;
    return std::max(2, std::min(10, int(mobileDroidVisualScale157(droid) * 2.f + .5f)));
}
int mobileUnitCollisionScan165(const DROID *droid, int nativeRange)
{
    if (mobileGroundUnitHalfScale165(droid) == 2) {
        // A normal-size truck must still see larger ground tanks around it.
        if (NetPlay.bComms || !droid || droid->isFlying() || droid->isTransporter()) return nativeRange;
    }
    const int scale = std::max(1, std::min(5, int(mobileUnitVisualScale())));
    return nativeRange * scale;
}
static SDWORD mobileNativeObjRadius165(const BASE_OBJECT *psObj);
SDWORD moveObjRadius(const BASE_OBJECT *psObj)
{
    const SDWORD radius = mobileNativeObjRadius165(psObj);
    const DROID *droid = castDroid(psObj);
    return droid ? (radius * mobileGroundUnitHalfScale165(droid) + 1) / 2 : radius;
}
'''
OBSERVE=r'''
// Read-only native QA observation, inactive unless an external observer requests it.
static void mobileObserveUnitClearance165()
{
    static uint32_t checked = 0;
    if (uint32_t(realTime - checked) < 500) return;
    checked = realTime;
    FILE *request = fopen("/tmp/warzone-unit-clearance-observe", "r");
    if (!request) return;
    fclose(request);
    FILE *f = fopen("/tmp/warzone-unit-clearance-165.json.tmp", "w");
    if (!f) return;
    fprintf(f,"{\"gameTime\":%u,\"online\":%s,\"units\":[",unsigned(gameTime),NetPlay.bComms?"true":"false");
    bool first = true;
    for (unsigned p = 0; p < MAX_PLAYERS; ++p) for (const DROID *d : apsDroidLists[p]) {
        if (!first) fputs(",",f); first=false;
        fprintf(f,"{\"id\":%u,\"player\":%u,\"x\":%d,\"y\":%d,\"type\":%d,\"radius\":%d,\"nativeRadius\":%d,\"halfScale\":%d,\"modelRadius\":%d,\"order\":%d,\"status\":%d,\"selected\":%s}",
          unsigned(d->id),p,int(d->pos.x),int(d->pos.y),int(d->droidType),int(moveObjRadius(d)),int(mobileNativeObjRadius165(d)),mobileGroundUnitHalfScale165(d),d->sDisplay.imd?int(d->sDisplay.imd->radius):0,int(d->order.type),int(d->sMove.Status),d->selected?"true":"false");
    }
    fputs("]}",f);fclose(f);
    rename("/tmp/warzone-unit-clearance-165.json.tmp","/tmp/warzone-unit-clearance-165.json");
}
'''

def compile_source(source,text,group):
 out=O/'source'/group;out.mkdir(parents=True,exist_ok=True)
 p=out/Path(source).name;obj=out/(p.name+'.o');p.write_text(text)
 target='src/CMakeFiles/warzone2100.dir/'+source.removeprefix('src/')+'.o'
 original=H['run'](['ninja','-C',str(C/'build'),'-t','commands',target]).splitlines()[-1];cmd=shlex.split(original)
 for flag,val in [('-o',str(obj)),('-MF',str(obj)+'.d'),('-MT',str(obj)),('-c',str(p))]:cmd[cmd.index(flag)+1]=val
 cmd[1:1]=['-iquote',str((C/'source'/source).parent)]
 H['execute'](cmd,C,H['environment'](C),out/(p.name+'.log'))
 print('Compiled '+group+'/'+p.name,flush=True);return str(obj)

def move_source(base):
 s=base.read_text()
 # The native body-class rules remain the source of physical dimensions.
 s=once(s,'SDWORD moveObjRadius(const BASE_OBJECT *psObj)\n{','static SDWORD mobileNativeObjRadius165(const BASE_OBJECT *psObj)\n{')
 s=once(s,'// Maximum size of an object for collision',POLICY+'\n// Maximum size of an object for collision')
 s=s.replace('gridStartIterate(psDroid->pos.x, psDroid->pos.y, OBJ_MAXRADIUS)','gridStartIterate(psDroid->pos.x, psDroid->pos.y, mobileUnitCollisionScan165(psDroid, OBJ_MAXRADIUS))')
 s=once(s,'gridStartIterate(psDroid->pos.x, psDroid->pos.y, SHUFFLE_DIST)','gridStartIterate(psDroid->pos.x, psDroid->pos.y, mobileUnitCollisionScan165(psDroid, SHUFFLE_DIST))')
 s=once(s,'shuffleMove = SHUFFLE_MOVE;','shuffleMove = (SHUFFLE_MOVE * mobileGroundUnitHalfScale165(psDroid) + 1) / 2;')
 s=once(s,'void moveUpdateDroid(DROID *psDroid)\n{',OBSERVE+'\nvoid moveUpdateDroid(DROID *psDroid)\n{\n    mobileObserveUnitClearance165();')
 return s

def link(v,objects):
 baseline=R/'vendor/native-truck-size-157/raw'/v/'build.json';cmd=json.loads(baseline.read_text())['isolatedCommand'][:];changes=[]
 for suffix,obj in [('/move.cpp.o',objects['maze' if v=='maze' else 'offline']),('/steering/collision_avoidance_behavior.cpp.o',objects['avoid'])]:
  ids=[i for i,x in enumerate(cmd)if x.endswith(suffix)];assert len(ids)==1
  i=ids[0];changes.append({'before':cmd[i],'after':obj});cmd[i]=obj
 out=O/'raw'/v;out.mkdir(parents=True,exist_ok=True);cmd[cmd.index('-o')+1]=str(out/'warzone2100.html')
 H['execute'](cmd,C,H['environment'](C),out/'link.log')
 (out/'build.json').write_text(json.dumps({'isolatedCommand':cmd,'baseline':str(baseline),'changes':changes,'scope':'Native offline ground movement radius, avoidance/shuffle query range and shuffle distance follow existing effective unit size. Online simulation remains stock; Campaign/World engines not linked.'},indent=2));print('Linked '+v,flush=True)

if __name__=='__main__':
 avoid=(C/'source/src/steering/collision_avoidance_behavior.cpp').read_text()
 avoid=once(avoid,'namespace steering\n{','extern int mobileUnitCollisionScan165(const DROID *, int);\n\nnamespace steering\n{')
 avoid=once(avoid,'gridStartIterate(ctx.currentPos.x, ctx.currentPos.y, OBSTACLE_SCAN_RADIUS)','gridStartIterate(ctx.currentPos.x, ctx.currentPos.y, mobileUnitCollisionScan165(ctx.droid, OBSTACLE_SCAN_RADIUS))')
 tasks=[('offline','src/move.cpp',move_source(C/'source/src/move.cpp')),('maze','src/move.cpp',move_source(Path('/mnt/c/timerApp/releases/maze-09983-qa/native/src/move.cpp'))),('avoid','src/steering/collision_avoidance_behavior.cpp',avoid)]
 with ThreadPoolExecutor(max_workers=2)as pool:objs=dict(zip([t[0]for t in tasks],pool.map(lambda t:compile_source(t[1],t[2],t[0]),tasks)))
 with ThreadPoolExecutor(max_workers=2)as pool:list(pool.map(lambda v:link(v,objs),['shared','towers','maze']))
