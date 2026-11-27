import importlib.util
from pathlib import Path
p=Path('work/towers-wheel-118/final-checks118.py');sp=importlib.util.spec_from_file_location('fc',p);f=importlib.util.module_from_spec(sp);sp.loader.exec_module(f)
def check(name,ok,detail=None):
 with (f.Q/'delivery-checks.jsonl').open('a') as out:out.write(f.json.dumps(dict(name=name,passed=bool(ok),detail=detail,utc=f.datetime.datetime.now(f.datetime.timezone.utc).isoformat()))+'\n')
 assert ok,name+': '+str(detail)
 print('PASS DELIVERY',name,flush=True)
f.check=check

def wheel(name,save=True):
 f.mainwheel();a=f.geometry(f.state());check(name+' main seven actions',[b['key'] for b in f.state()['sectors']]==['menu','build','factory','patrol','units','combat','research']);f.menu();s=f.state();expected=['save','queue','players','music','help'] if save else ['queue','players','music','help'];keys=[b['key'] for b in s['sectors']];check(name+' menu has only supported visible actions',keys[:len(expected)]==expected and all(b['visible'] for b in s['sectors']) and ('save' in keys)==save and f.geometry(s)==a and not s['sideMenu'],keys);f.tap('#cw-centre');f.wait(lambda s:s['wheel']['open'] and not s['wheel']['menu'])

f.install_check();check('Exact delivery APK installed',True,f.json.loads((f.Q/'installed-identity.json').read_text()))
f.route_tap('Towers');f.route_tap('PLAY');f.loaded('delivery-towers','towers');f.header('delivery towers');wheel('Towers');f.save_final('delivery Towers');f.build_final('delivery Towers');f.ui.adb('shell','wm','size','1280x720');f.viewport(1280,720);f.header('delivery compact');f.menu();f.shot('DELIVERY-towers-compact');f.tap('#cw-centre');f.ui.adb('shell','wm','size','2400x1080');f.viewport(2400,1080);f.leave('delivery Towers')
f.route_tap('PLAY SURVIVAL');f.route_tap('TDN2');f.route_tap('PLAY SURVIVAL');f.loaded('delivery-tdn2','survival');f.header('delivery TDN2');wheel('TDN2');f.save_final('delivery TDN2');f.wave_checks('delivery TDN2');f.leave('delivery TDN2')
f.route_tap('Wave');f.route_tap('PLAY SURVIVAL');f.loaded('delivery-wave','survival');f.header('delivery Wave');wheel('Wave');w=f.wave();check('Delivery Wave correct map identity',w['map']=='wave' and w['total']==60,w);f.wave_checks('delivery Wave');f.leave('delivery Wave')
f.route_tap('‹ BACK');r=f.routes.native();f.route_tap(next(b['text'] for b in r['controls'] if b['text'].startswith('REWARDS ')));f.route_tap('CRYSTAL SKIRMISH');f.loaded('delivery-crystal','skirmish');wheel('Crystal',False);s=f.state();check('Crystal retains its native FFA identity and no wave HUD',s['ffa']['map']=='crystal-skirmish' and f.e("document.getElementById('cw-wave').hidden"),s['ffa']);f.menu();f.shot('DELIVERY-crystal-supported-menu');f.tap('#cw-centre');n=f.bo();check('Crystal native Build opens',n['last']['accepted'] and f.state()['panels']['buildOpen'],n['group']);f.bc();f.leave('delivery Crystal')
check('Delivery relevant checks complete',True)
f.ui.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');(f.Q/'test-completed.json').write_text(f.json.dumps(dict(completedUtc=f.datetime.datetime.now(f.datetime.timezone.utc).isoformat(),stoppedWhenChecksComplete=True),indent=2));print('TESTING STOPPED',flush=True)
