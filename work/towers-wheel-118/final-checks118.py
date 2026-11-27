from test118 import *
# Record final-APK checks separately from earlier candidate observations.
basecheck=check
def check(name,ok,detail=None):
 with (Q/'final-checks.jsonl').open('a') as f:f.write(json.dumps(dict(name=name,passed=bool(ok),detail=detail,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))+'\n')
 assert ok,name+': '+str(detail)
 print('PASS FINAL',name,flush=True)

def loaded(name,mode):
 ready();routes.wait(lambda n:n['loadingOverlay'] is None,25);shot(name+'-final-ready');s=state();check(name+' final native world',s['wheel']['mode']==mode and s['worldReady'] and s['hudReady'],s.get('compatibility'));return s

def chrome(name,has_wave=True):
 s=state();check(name+' logo and clean header',not [k for k in s['headerActions'] if k in ['save','menu']],s['headerActions'])
 if has_wave:header(name)
 else:check(name+' no Towers wave overlay',e("document.getElementById('cw-wave').hidden"))
 mainwheel();s=state();a=geometry(s);check(name+' seven main actions',[b['key'] for b in s['sectors']]==['menu','build','factory','patrol','units','combat','research']);shot(name+'-final-main');menu();s=state();check(name+' same-position services menu',geometry(s)==a and not s['sideMenu'] and [b['key'] for b in s['sectors']][:5]==['save','queue','players','music','help'] and 'return' not in [b['key'] for b in s['sectors']]);shot(name+'-final-menu');ui.back();wait(lambda s:s['wheel']['open'] and not s['wheel']['menu']);check(name+' Back restores main',True)

def save_final(name):
 menu();tap('#cw-sectors [data-cw=save]');sv=saved();check(name+' final native Save completes',sv['phase']=='saved' and not sv['error'],sv);shot(name+'-final-saved');return sv

def build_final(name):
 n=bo();check(name+' final Build native selection',n['last']['accepted'] and n['group'],n['group']);bc();n=bo();check(name+' final direct Build-close-Build',n['last']['accepted'] and n['pending'] is None);bc()

def rewards_final(name):
 menu();check(name+' final Rewards retained','rewards' in [b['key'] for b in state()['sectors']]);tap('#cw-sectors [data-cw=rewards]');r=routes.wait(lambda s:any('crystals per completed wave' in b['text'] for b in s['controls']),12);check(name+' final native Rewards',True,[b['text'] for b in r['controls']][:7]);ui.back();ready();mainwheel();check(name+' final Rewards input return',state()['wheel']['open'])

if __name__=='__main__':
 install_check();check('Final exact installed APK',True,json.loads((Q/'installed-identity.json').read_text()))
 route_tap('Towers');route_tap('PLAY');loaded('towers','towers');chrome('towers');save_final('towers');build_final('towers');rewards_final('towers');wave_checks('towers final')
 ui.adb('shell','wm','size','1280x720');viewport(1280,720);header('towers final compact');mainwheel();a=geometry(state());menu();check('final compact menu footprint',a==geometry(state()));shot('towers-final-compact');tap('#cw-centre');ui.adb('shell','wm','size','2400x1080');viewport(2400,1080);leave('towers final')
 route_tap('PLAY SURVIVAL');route_tap('TDN2');route_tap('PLAY SURVIVAL');loaded('tdn2','survival');chrome('tdn2');save_final('tdn2');build_final('tdn2');rewards_final('tdn2');w=wave();check('TDN2 final native identity',w['mode']=='survival' and w['map']=='tdn2' and w['total']==60,w);wave_checks('tdn2 final');leave('tdn2 final')
 route_tap('Wave');route_tap('PLAY SURVIVAL');loaded('wave','survival');chrome('wave');save_final('wave');w=wave();check('Wave final native identity',w['mode']=='survival' and w['map']=='wave' and w['total']==60,w);wave_checks('wave final');leave('wave final')
 route_tap('‹ BACK');r=routes.native();route_tap(next(b['text'] for b in r['controls'] if b['text'].startswith('REWARDS ')));routes.wait(lambda n:any(b['text']=='CRYSTAL SKIRMISH' for b in n['controls']),10);route_tap('CRYSTAL SKIRMISH');loaded('crystal','skirmish');chrome('crystal',False);s=state();check('Crystal final FFA identity',s['ffa']['mode']=='ffa' and s['ffa']['map']=='crystal-skirmish',s['ffa']);build_final('crystal');save_final('crystal');leave('crystal final')
 print('Final relevant integrated journeys completed',flush=True)
