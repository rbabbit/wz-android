from journey118 import *
import hashlib

def wave():
 return e("""(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,r=g.__warzoneTowersWaves?.report(),w=r?.snapshot;return JSON.stringify({writes:r?.commandWrites,pending:r?.pendingCommand,phase:w?.phase,mode:w?.mode,map:w?.map,nativeLevel:w?.nativeLevel,wave:w?.wave,total:w?.totalRounds,next:w?.nextWaveIn,last:w?.lastCommand,enemy:w?.enemyDroids,incoming:w?.incoming,upcoming:w?.upcoming,completed:w?.completedWaves});})()""")

def ww(test,seconds=20):
 end=min(time.time()+seconds,DEADLINE);last=None
 while time.time()<end:
  last=wave()
  if test(last):return last
  time.sleep(.2)
 raise RuntimeError('Wave state timeout '+str(last))

def header(name):
 x=e("""(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,w=document.getElementById('cw-wave'),h=document.getElementById('cw-header'),b=document.getElementById('cw-brand'),r=e=>e?.getBoundingClientRect().toJSON(),original=document.getElementById('warzone-towers-wave-hud')||g.document.getElementById('warzone-towers-wave-hud');return JSON.stringify({wave:!w.hidden,wr:r(w),hr:r(h),br:r(b),title:w.querySelector('strong').textContent,detail:w.querySelector('small').textContent,originalTitle:original?.querySelector('strong')?.textContent,originalDetail:original?.querySelector('.wt-wave-detail')?.textContent,logo:!!b.getClientRects().length,actions:[...h.querySelectorAll('button')].filter(e=>e.getClientRects().length).map(e=>e.dataset.cw),incoming:r(document.getElementById('wt-wave-incoming')),skip:r(w.querySelector('button')),viewport:[innerWidth,innerHeight]});})()""")
 if x['title']!=x['originalTitle']:
  end=time.time()+2
  while time.time()<end:
   fresh=e("(()=>{let w=document.getElementById('cw-wave'),o=document.getElementById('warzone-towers-wave-hud');return JSON.stringify({title:w.querySelector('strong').textContent,original:o.querySelector('strong').textContent});})()")
   if fresh['title']==fresh['original']:x['title']=fresh['title'];x['originalTitle']=fresh['original'];break
 check(name+' live wave in header right with logo',x['wave'] and x['logo'] and x['actions']==['nextWave'] and x['wr']['top']>=x['hr']['top'] and x['wr']['bottom']<=x['hr']['bottom']+.5 and x['wr']['left']>x['br']['right'] and x['wr']['right']<=x['viewport'][0] and x['title']==x['originalTitle'] and x['detail']==x['originalDetail'],x)
 check(name+' incoming below header and skip touch size',x['incoming']['top']>=x['hr']['bottom'] and x['skip']['height']>=32,x)
 return x

def wave_checks(name,skip=True):
 s=ready();check(name+' renderer fallback and world ready',s.get('compatibility',{}).get('uncompressedTerrain') and s['compression']=='textureCompression=0',s.get('compatibility'));header(name)
 w=wave();check(name+' native waves retained',w['mode'] in ['tower-defense','survival'] and w['total']>0,w)
 if w['phase']=='countdown':
  nxt=ww(lambda n:n['next']<w['next']);check(name+' countdown updates from native state',True,{'before':w,'after':nxt})
 if skip:
  before=wave();tap('#cw-wave [data-cw=nextWave]');after=ww(lambda n:n['writes']==before['writes']+1 and not n['pending'] and n['last'] and (n['wave']>before['wave'] or n['phase']=='active'),25);check(name+' physical Skip Wave acknowledged natively',True,{'before':before,'after':after})
  w=ww(lambda n:bool(n.get('incoming',{})) and n['incoming'].get('units'),15)
  tap_panel('#wt-wave-incoming>button');check(name+' incoming list expands',e("document.querySelector('#wt-wave-incoming>button').getAttribute('aria-expanded')==='true'"));shot(name+'-wave-active-incoming');tap_panel('#wt-wave-incoming>button')

def rewards(name):
 menu();keys=[b['key'] for b in state()['sectors']];check(name+' Rewards on menu wheel','rewards' in keys,keys);tap('#cw-sectors [data-cw=rewards]')
 r=routes.wait(lambda s:any('crystals per completed wave' in b['text'] for b in s['controls']),12);check(name+' native Rewards opens',True,[b['text'] for b in r['controls']][:12]);shot(name+'-rewards');ui.back();ready();mainwheel();check(name+' input restored after Rewards',state()['wheel']['open'])

def leave(name):
 if state()['wheel']['menu']:tap('#cw-centre')
 if state()['wheel']['open']:tap('#cw-centre')
 ui.back();ui.wait('Return to main menu?',12);ui.tap('Return');routes.wait(lambda s:s['loadingOverlay'] is None and len(s['controls'])>5,25);check(name+' normal Android Back return',True)

def install_check():
 p=Q/'final118.apk';digest=hashlib.file_digest(p.open('rb'),'sha256').hexdigest();path=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[1];actual=ui.adb('shell','sha256sum',path).decode().split()[0];check('Exact installed APK',digest==actual,digest);(Q/'installed-identity.json').write_text(json.dumps(dict(sha256=digest,packagePath=path),indent=2))

if __name__=='__main__':
 install_check();route_tap('Towers');route_tap('PLAY');wave_checks('towers-easy');journey('towers-easy',False);rewards('towers-easy');
 ui.adb('shell','wm','size','1280x720');viewport(1280,720);header('towers compact');mainwheel();a=geometry(state());menu();check('towers compact menu footprint',a==geometry(state()));shot('towers-compact-header-menu');tap('#cw-centre');ui.adb('shell','wm','size','2400x1080');viewport(2400,1080);leave('towers-easy')
 print('Towers easy focused checks complete',flush=True)
