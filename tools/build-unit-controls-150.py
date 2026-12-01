"""Extend existing guarded local selection; retain every variant's active link."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import runpy,json
R=Path(__file__).resolve().parents[1];O=R/'vendor/native-unit-controls-150';O.mkdir(exist_ok=True)
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'))
C={'offline':Path('/home/punkech/wz-blueprint-20261107'),'multiplayer':Path('/home/punkech/wz-mp-070')}
def once(s,a,b):
 if s.count(a)!=1:raise RuntimeError('Unexpected source anchor '+a[:70])
 return s.replace(a,b,1)
PREDICATE='''const bool combat = droid->asWeaps[0].nStat > 0 && !droid->isTransporter();
        const auto propulsion = droid->getPropulsionStats()->propulsionType;
        const bool borg = propulsion == PROPULSION_TYPE_LEGGED;
        const bool tank = propulsion == PROPULSION_TYPE_WHEELED || propulsion == PROPULSION_TYPE_HALF_TRACKED
            || propulsion == PROPULSION_TYPE_TRACKED || propulsion == PROPULSION_TYPE_HOVER;
'''
def compile_one(name):
 family='multiplayer' if name=='multiplayer' else 'offline';out=O/'source'/name;out.mkdir(parents=True,exist_ok=True)
 if name=='multiplayer':
  filename='quickjs_backend.cpp';s=(R/'vendor/native-zoom-8500-147/source/multiplayer'/filename).read_text()
  s=once(s,'if(allowed&&(action=="deselect"||action=="select-box"||action=="select-visible-trucks")) {','''if(allowed&&(action=="select-combat-tanks"||action=="select-combat-borgs")) {
        if(!InGameOpUp&&!isInGamePopupUp&&!bLoadSaveUp&&intMode==INT_NORMAL&&!gamePaused()&&!gameUpdatePaused()
            &&mpMobileCombatPolicy.requestedSuspended) {
            selDroidDeselect(selectedPlayer);
            for(DROID *droid:apsDroidLists[selectedPlayer]) {
                '''+PREDICATE+'''
                if(isSelectable(droid)&&combat&&(action=="select-combat-tanks"?tank:borg))SelectDroid(droid,true);
            }
            intRefreshScreen();triggerEventSelected();ok=true;
        }
    }
    if(allowed&&(action=="deselect"||action=="select-box"||action=="select-visible-trucks")) {''')
 else:
  filename='hci.cpp';base=R/('vendor/native-steering-114/generated/offline/shared-hci.cpp' if name=='shared' else 'vendor/native-093/source/offline/src/hci.cpp');s=base.read_text()
  s=once(s,'if(request["action"]!="select-visible-trucks"){normalMobileConstructorAckV90["reason"]="unknown-action";return;}',
   'const auto action=request["action"].get<std::string>();\n    if(action!="select-visible-trucks"&&action!="select-combat-tanks"&&action!="select-combat-borgs"){normalMobileConstructorAckV90["reason"]="unknown-action";return;}')
  s=once(s,'''for(DROID *droid:apsDroidLists[selectedPlayer])
        if(isSelectable(droid)&&objectOnScreen(droid,0)
            &&(droid->droidType==DROID_CONSTRUCT||droid->droidType==DROID_CYBORG_CONSTRUCT))wanted.insert(droid->id);''',
   '''for(DROID *droid:apsDroidLists[selectedPlayer]) {
        '''+PREDICATE+'''
        const bool match=action=="select-visible-trucks"?(objectOnScreen(droid,0)
            &&(droid->droidType==DROID_CONSTRUCT||droid->droidType==DROID_CYBORG_CONSTRUCT))
            :combat&&(action=="select-combat-tanks"?tank:borg);
        if(isSelectable(droid)&&match)wanted.insert(droid->id);
    }''')
 p=out/filename;p.write_text(s);obj=out/(filename+'.o');_,cmd=H['compile_command'](C[family],'src/'+filename,p,obj)
 cmd[1:1]=sum((['-iquote',str(R/x)] for x in ['vendor/native-093/source/common','vendor/native-091/source/common','vendor/native-090/source/common','vendor/native-patrol/source']),[])
 if name=='shared':cmd.insert(1,'-DWZ_ENABLE_ARMY_STEERING=1')
 H['execute'](cmd,C[family],H['environment'](C[family]),out/'compile.log');print('Compiled '+name,flush=True)
 return str(obj)
def link(v,objects):
 family='multiplayer' if v=='multiplayer' else 'offline';name='shared' if v in ['shared','campaign'] else 'multiplayer' if v=='multiplayer' else 'towers'
 base=R/('vendor/native-steering-114/raw/shared/steering-build.json' if v=='campaign' else 'vendor/native-defence-scale-148/raw/'+v+'/build.json')
 cmd=json.loads(base.read_text())['isolatedCommand'][:];suffix='/quickjs_backend.cpp.o' if v=='multiplayer' else '/hci.cpp.o'
 ids=[i for i,x in enumerate(cmd) if x.endswith(suffix)];assert len(ids)==1;cmd[ids[0]]=objects[name]
 out=O/'raw'/v;out.mkdir(parents=True,exist_ok=True);cmd[cmd.index('-o')+1]=str(out/'warzone2100.html')
 H['execute'](cmd,C[family],H['environment'](C[family]),out/'link.log')
 (out/'build.json').write_text(json.dumps({'isolatedCommand':cmd,'baseline':str(base),'campaignOriginalSizes':v=='campaign'},indent=2));print('Linked '+v,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=2) as pool:objects=dict(zip(['shared','towers','multiplayer'],pool.map(compile_one,['shared','towers','multiplayer'])))
 with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(lambda v:link(v,objects),['shared','towers','multiplayer','maze','campaign']))
