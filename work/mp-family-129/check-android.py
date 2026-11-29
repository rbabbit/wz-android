"""Exact-APK native joins. Runtime reply fixtures are explicitly recorded, never shipped."""
from pathlib import Path
import sys,time,json,re,datetime
R=Path.cwd();Q=R/'work/mp-family-129'
IDENTITY=json.loads((Q/'installed-identity.json').read_text())
sys.path.insert(0,str(R/'work/mp-room-122'));import live122 as l
import routes122;routes122.DEADLINE=float('inf');l.ui.OUT=Q

def save(name,x):(Q/(name+'.json')).write_text(json.dumps(x,indent=2))
def check(name,condition,detail=None):
 row={'name':name,'passed':bool(condition),'detail':detail,'apkSHA256':IDENTITY['sha256'],'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 with (Q/'checks.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(('PASS ' if condition else 'FAIL ')+name,flush=True);assert condition,row
def snapshot():return l.ev("JSON.stringify({phase:PcMultiplayerSession.phase,active:PcMultiplayerSession.active,notice:document.getElementById('notice')?.textContent,audit:JSON.parse(sessionStorage.getItem('family129')||'null'),sockets:PcMultiplayerSession.report().sockets})")
def landing():
 end=time.monotonic()+20
 while time.monotonic()<end:
  try:
   v=l.ev("JSON.stringify({phase:PcMultiplayerSession.phase,ready:typeof PcLobbyHttp,loading:PcLobbyUi.snapshot().loading,games:PcLobbyUi.snapshot().games.length})")
   if v and v['phase']=='lobby' and v['ready']=='object' and not v['loading'] and v['games']:return
  except RuntimeError:pass
  time.sleep(.2)
 raise RuntimeError('Landing not ready')
def leave(label):
 l.ev("PcMultiplayerSession.requestReturn('Connection verification complete');true");landing();check(label+' returned to usable lobby',True)
def log():return l.ui.adb('logcat','-d','-v','threadtime','-s','WarzoneMultiplayer:I','*:S').decode(errors='replace')

SETUP=r'''(()=>{
 const mode=MODE,primary=PRIMARY;let responses=0;const held=[];
 sessionStorage.setItem('family129',JSON.stringify({mode,events:[]}));
 const record=row=>{let a=JSON.parse(sessionStorage.getItem('family129'));a.events.push({at:Date.now(),...row});sessionStorage.setItem('family129',JSON.stringify(a));};
 const receive=PcLobbyHttp.receive;
 PcLobbyHttp.receive=function(...args){
  try{let x=mode==='empty-all'&&args[1]===0?{connections:[],joinToken:''}:JSON.parse(atob(args[3]));if(Array.isArray(x.connections)||x.code){
   responses++;record({kind:'response',status:args[1],count:x.connections?.length,code:x.code,types:x.connections?.map(c=>c.type)});
   if((mode==='empty-first'&&responses<=primary)||mode==='empty-all'||(mode==='cancel'&&responses<=primary)){
    x={connections:[],joinToken:x.joinToken||''};args[1]=200;args[3]=btoa(JSON.stringify(x));args[4]='';record({kind:'injected-empty',response:responses});
   }else if(mode==='denied'){args[1]=406;args[3]=btoa(JSON.stringify({code:'HOST_DISALLOWED_JOIN_SOURCE',message:'Host disallows this source'}));args[4]='';}
   else if(mode==='gns'){x.connections=[{type:'gns:ip4',host:'127.0.0.1',port:9}];x.joinToken='';args[1]=200;args[3]=btoa(JSON.stringify(x));args[4]='';}
   else if(mode==='cancel'){held.push(args);record({kind:'held-completed-response'});return true;}
  }}catch(error){record({kind:'fixture-error',error:String(error)});}
  return receive.apply(this,args);
 };
 globalThis.cancelHeldFamily129=()=>{PcMultiplayerSession.requestReturn('Cancel verification');return held.map(args=>receive.apply(PcLobbyHttp,args));};
 const message=PcMultiplayerSession.message;PcMultiplayerSession.message=function(text){if(/Empty lobby|Gathering connection|NET_ACCEPTED|Failed to join|No supported|HOST_DISALLOWED|connection addresses/.test(text))record({kind:'native',text:String(text).slice(0,1200)});return message.apply(this,arguments);};
 LAUNCH
})()'''

def public(label,name='Arc-Mw Mod v160',mode='normal',expected='room',waitFiles=False):
 landing();l.ev('PcNativeLobby.refresh();true');landing()
 rows=l.ev('JSON.stringify(PcLobbyUi.snapshot().games)');row=next((x for x in rows if x['name']==name),None)
 check(label+' room currently listed',row is not None, None if row is None else {k:row[k] for k in ['id','name','map','connections']})
 # Android CLI lobby joins request both native families; neither uses a saved endpoint.
 primary=2
 code=SETUP.replace('MODE',json.dumps(mode)).replace('PRIMARY',str(primary)).replace('LAUNCH',"return PcNativeLobby.join("+json.dumps(row['id'])+");")
 l.ui.adb('logcat','-c');check(label+' native lobby join requested',l.ev(code))
 seen=False;end=time.monotonic()+55;v=None
 while time.monotonic()<end:
  try:v=snapshot()
  except RuntimeError:time.sleep(.2);continue
  if not v:time.sleep(.2);continue
  seen=seen or v['active']
  if v['phase']=='room' or seen and not v['active']:break
  if mode=='cancel' and any(x['kind']=='held-completed-response' for x in (v.get('audit')or{}).get('events',[])):break
  time.sleep(.2)
 save(label,v);text=log();(Q/(label+'.log')).write_text(text)
 try:
  if expected=='room':
   check(label+' native room accepted',v['phase']=='room',v.get('notice'))
   native=l.state();save(label+'-native',native);check(label+' native snapshot ready',native.get('native',{}).get('ready'))
   if waitFiles:
    native=l.wait(lambda x:x['phase']=='room' and x.get('native',{}).get('ready') and not x['native'].get('local',{}).get('downloading',True),45)
    save(label+'-downloaded-native',native);check(label+' native map/mod download completed',not native['native']['local']['downloading'])
   (Q/(label+'.png')).write_bytes(l.ui.adb('exec-out','screencap','-p'))
   if mode=='empty-first':
    check(label+' empty primary triggered actual IPv4 HTTPS fallback','Lobby family connect ip4 address=' in text and 'Empty lobby reply;' in text)
    check(label+' fresh real fallback response observed',len([x for x in v['audit']['events'] if x['kind']=='response'])>primary)
   else:check(label+' successful primary did not invoke fallback','Lobby family connect' not in text and 'Empty lobby reply;' not in text)
  elif expected=='empty':
   check(label+' bounded empty fallback ended',not v['active'] and 'no connection addresses' in (v['notice']or''),v.get('notice'))
   check(label+' fallback occurred exactly once',sum('Empty lobby reply;' in x.get('text','') for x in v['audit']['events'] if x['kind']=='native')==1)
   check(label+' no repeated request loop',len([x for x in v['audit']['events'] if x['kind']=='response'])==primary*2)
  elif expected=='denied':
   check(label+' native host rejection body preserved',not v['active'] and 'Returned Error' not in (v['notice']or'') and 'HOST_DISALLOWED_JOIN_SOURCE' in text,v.get('notice'))
   check(label+' host denial did not invoke fallback','Empty lobby reply;' not in text and 'Lobby family connect' not in text)
  elif expected=='gns':
   check(label+' unsupported transport diagnosed',not v['active'] and 'unsupported or incomplete' in (v['notice']or''),v.get('notice'))
   check(label+' unsupported transport did not invoke fallback','Empty lobby reply;' not in text)
  elif expected=='cancel':
   check(label+' completed fallback response held for cancellation',any(x['kind']=='held-completed-response' for x in (v.get('audit')or{}).get('events',[])))
   delivered=l.ev('cancelHeldFamily129()');check(label+' canceled family routes reject late callbacks',bool(delivered) and not any(delivered),delivered);landing();v=snapshot();check(label+' cancellation remains in lobby',not v['active'] and v['phase']=='lobby')
 finally:
  try:
   if v and v['active']:leave(label)
   else:landing()
  except RuntimeError:raise

def private(label,host,chat=False):
 landing();generation=l.native()['landingGeneration'];assert generation
 launch="(()=>{const ok=start(['--join="+host+"','--window','--resolution='+innerWidth+'x'+innerHeight,'--noshadows']);if(ok)AndroidMultiplayer.landingSessionStarted("+json.dumps(generation)+");return ok;})()"
 check(label+' join requested',l.ev(launch))
 try:
  s=l.wait(lambda x:x['phase']=='room' and x.get('native',{}).get('ready'),45);save(label,s);check(label+' real private native room accepted',True)
  if chat:
   message='129 '+label+' connection check'
   l.ev("(()=>{const i=document.getElementById('mp-room-chat-input');i.value="+json.dumps(message)+";i.dispatchEvent(new Event('input',{bubbles:true}));document.getElementById('mp-room-chat-send').click();return true;})()")
   end=time.monotonic()+10;room=''
   while time.monotonic()<end:
    room=l.ev("document.getElementById('mp-room-chat-log').innerText")
    if message in room:break
    time.sleep(.2)
   check(label+' native chat echo',message in room);save(label+'-chat',room)
 finally:leave(label)

def cellular():
 l.ui.adb('shell','svc','data','enable');l.ui.adb('shell','svc','wifi','disable')
 end=time.monotonic()+25
 while time.monotonic()<end:
  c=l.ui.adb('shell','dumpsys','connectivity').decode();active=re.search(r'Active default network: (\d+)',c)
  agent=re.search(r'NetworkAgentInfo\{network\{'+active[1]+r'\}[\s\S]*?nc\{\[ Transports: ([A-Z|]+) Capabilities: ([^\]]+)',c) if active else None
  if agent and agent[1]=='CELLULAR' and 'VALIDATED' in agent[2]:break
  time.sleep(.3)
 else:raise RuntimeError('Validated emulator mobile default unavailable')
 (Q/'cellular-connectivity.txt').write_text(c);check('Validated emulator CELLULAR default',True,active[1])

def restore():
 before=json.loads((Q/'network-before.json').read_text())
 for field,service in [('wifi_on','wifi'),('mobile_data','data')]:l.ui.adb('shell','svc',service,'enable' if before[field]=='1' else 'disable')
 save('network-restored',before)

if __name__=='__main__':
 try:
  if '--wifi' in sys.argv:
   public('wifi-wave-primary');public('wifi-wave-fallback',mode='empty-first')
   private('wifi-private-ipv4','10.0.2.2:22122',True)
   private('wifi-private-ipv6','[::1]:22127',True)
  if '--private-wifi' in sys.argv:
   private('wifi-private-ipv4','10.0.2.2:22122',True)
   private('wifi-private-ipv6','[::1]:22127',True)
  if '--fallback' in sys.argv:
   public('wifi-emaj-primary',name='EMAG FFA [4p]')
   public('wifi-emaj-fallback',name='EMAG FFA [4p]',mode='empty-first')
  if '--matrix' in sys.argv:
   public('http406-preserved',name='EMAG FFA [4p]',mode='denied',expected='denied')
   public('unsupported-no-retry',name='EMAG FFA [4p]',mode='gns',expected='gns')
   public('empty-fallback-bounded',name='EMAG FFA [4p]',mode='empty-all',expected='empty')
   public('cancel-late-fallback',name='EMAG FFA [4p]',mode='cancel',expected='cancel')
  if '--cellular' in sys.argv:
   cellular();public('cellular-emaj-primary',name='EMAG FFA [4p]');public('cellular-emaj-fallback',name='EMAG FFA [4p]',mode='empty-first')
   private('cellular-private-ipv4','10.0.2.2:22122',True)
   private('cellular-private-ipv6','[::1]:22127',True)
  if '--wave-mobile' in sys.argv:
   cellular();public('cellular-wave-final',waitFiles=True)
 finally:restore()
