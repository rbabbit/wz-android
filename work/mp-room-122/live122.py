from pathlib import Path
import sys,time,json
R=Path.cwd();Q=R/'work/mp-room-122';sys.path.insert(0,str(R/'work/quick-services-109'));import live109 as L
ui=L.ui;ui.OUT=Q
def ev(s):return L.evaluate(s)
def state():return ev("(()=>{const w=document.getElementById('warzone-game-frame')?.contentWindow,m=w?.LaunchedModule||w?.Module;let native=null;try{native=JSON.parse(m.FS.readFile('/tmp/mp-mobile-room.json',{encoding:'utf8'}));}catch{}return JSON.stringify({phase:PcMultiplayerSession.phase,report:PcMultiplayerRoomUI.report(),native,viewport:[innerWidth,innerHeight],errors:PcMultiplayerSession.report().errors});})()")
def wait(test,seconds=45):
 end=time.time()+seconds
 while time.time()<end:
  s=state()
  if test(s):return s
  time.sleep(.3)
 raise RuntimeError(json.dumps(s)[:2500])
def join():
 # Read the private fixture's existing landing token; never replace a Java bridge.
 assert ev("start(['--join=10.0.2.2:22122','--window','--resolution='+innerWidth+'x'+innerHeight,'--noshadows'])")
 generation=native()['landingGeneration']
 assert generation
 ev('AndroidMultiplayer.landingSessionStarted('+json.dumps(generation)+');true')
 return wait(lambda s:s['phase']=='room' and s.get('native',{}).get('ready'),75)
def shot(name):ui.shot(name)
def native():
 import routes122
 routes122.DEADLINE=float('inf')
 return routes122.native('mp-state')
def tap(id):
 b=ev("(()=>{const e=document.getElementById("+json.dumps(id)+");e.scrollIntoView({block:'nearest',inline:'nearest'});const r=e.getBoundingClientRect();return JSON.stringify({x:r.x+r.width/2,y:r.y+r.height/2,dpr:devicePixelRatio,h:innerHeight});})()")
 view=native()
 if not (0<=b['y']<=b['h']):raise RuntimeError('Control outside visible viewport: '+id+' '+str(b))
 ui.adb('shell','input','tap',str(round(view['x']+b['x']*b['dpr']*view['scale'])),str(round(view['y']+b['y']*b['dpr']*view['scale'])))
if __name__=='__main__':
 s=join() if '--join' in sys.argv else state();(Q/('baseline-native.json' if '--baseline' in sys.argv else 'current.json')).write_text(json.dumps(s,indent=2));print(json.dumps(s)[:3500]);shot('baseline-joined' if '--baseline' in sys.argv else 'room122')
