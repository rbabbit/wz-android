from pathlib import Path
import sys,time,json,socket,select,threading,hashlib
R=Path.cwd();Q=R/'work/lobby-details-128/verify';Q.mkdir(exist_ok=True)
sys.path.insert(0,str(R/'work/mp-room-122'));import live122 as l
import routes122;routes122.DEADLINE=float('inf')
l.ui.tap('Multiplayer')
end=time.monotonic()+20
while time.monotonic()<end:
 try:
  v=l.ev("JSON.stringify({ready:typeof PcLobbyHttp,games:PcLobbyUi.snapshot().games.length,phase:PcMultiplayerSession.phase})")
  if v and v.get('ready')=='object' and v.get('games'):break
 except RuntimeError:pass
 time.sleep(.2)
else:raise RuntimeError('Prepared landing did not become ready')
print('Prepared landing ready',json.dumps(v),flush=True)
listener=socket.socket();listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);listener.bind(('127.0.0.1',22122));listener.listen(1);listener.settimeout(50)
target={};target_ready=threading.Event();stop=threading.Event();proof={'accepted':0,'bytes':0};relay_error=[]
def relay():
 a=b=None
 try:
  a,_=listener.accept();proof['accepted']+=1
  if not target_ready.wait(10):raise RuntimeError('Fresh target was not supplied')
  b=socket.create_connection((target['host'],target['port']),timeout=6);a.settimeout(None);b.settimeout(None);proof['upstreamConnected']=True
  while not stop.is_set():
   rr,_,_=select.select([a,b],[],[],.2)
   for src in rr:
    data=src.recv(65536)
    if not data:return
    (b if src is a else a).sendall(data);proof['bytes']+=len(data)
 except Exception as e:relay_error.append(type(e).__name__+': '+str(e))
 finally:
  for item in [a,b,listener]:
   if item:
    try:item.close()
    except OSError:pass
thread=threading.Thread(target=relay,daemon=True);thread.start()
setup=r'''(()=>{sessionStorage.setItem('verify128',JSON.stringify({events:[],queued:0}));let queue=[];const save=row=>{let a=JSON.parse(sessionStorage.getItem('verify128'));a.events.push({at:Date.now(),...row});a.queued=queue.length;sessionStorage.setItem('verify128',JSON.stringify(a));};const receive=PcLobbyHttp.receive;PcLobbyHttp.receive=function(...args){try{let x=JSON.parse(atob(args[3]));if(Array.isArray(x.connections)){queue.push(args);save({kind:'http',status:args[1],connections:x.connections.map(c=>({type:c.type,host:c.host,port:c.port}))});return true;}if(x.code)save({kind:'api-error',status:args[1],code:x.code});}catch{}return receive.apply(this,args);};globalThis.releaseVerifiedJoin=()=>{const pending=queue;queue=[];save({kind:'release',count:pending.length});for(const args of pending){const x=JSON.parse(atob(args[3]));for(const c of x.connections){c.host='::1';c.port=22127;c.type='tcp:ip6';}args[3]=btoa(JSON.stringify(x));receive.apply(PcLobbyHttp,args);}return pending.length;};const old=PcMultiplayerSession.message;PcMultiplayerSession.message=function(s){if(/Gathering connection details|Establishing connection|Failed to join|NET_ACCEPTED|No supported/.test(s))save({kind:'native',text:String(s).slice(0,900)});return old.apply(this,arguments);};const row=PcLobbyUi.snapshot().games.find(g=>g.name==='Arc-Mw Mod v160');if(!row)throw Error('Arc Wave room currently absent');save({kind:'target',id:row.id,name:row.name,map:row.map});return PcNativeLobby.join(row.id);})()'''
print('Native Wave join requested',l.ev(setup),flush=True)
released=False;seen=False;result=None;deadline=time.monotonic()+50
try:
 while time.monotonic()<deadline:
  v=l.ev("JSON.stringify({phase:PcMultiplayerSession.phase,active:PcMultiplayerSession.active,audit:JSON.parse(sessionStorage.getItem('verify128')||'null'),notice:document.getElementById('notice')?.textContent})")
  if not v:time.sleep(.2);continue
  seen=seen or v.get('active',False)
  events=(v.get('audit')or{}).get('events',[]);rows=[x for x in events if x.get('kind')=='http']
  if not released and len(rows)>=2:
   endpoints=[c for x in rows for c in x['connections']]
   assert endpoints and all(c['host']==endpoints[0]['host'] and c['port']==endpoints[0]['port'] for c in endpoints),'Fixture cannot merge different endpoints'
   target.update(endpoints[0]);target_ready.set();print('Fresh endpoint received; releasing signed replies through IPv6 fixture',l.ev('releaseVerifiedJoin()'),flush=True);released=True
  if v['phase']=='room':
   state=l.state();(Q/'ipv6-wave-room.json').write_text(json.dumps(state,indent=2));(Q/'ipv6-wave-room.png').write_bytes(l.ui.adb('exec-out','screencap','-p'));result={'passed':True,'phase':'room','nativeReady':state.get('native',{}).get('ready'),'events':events,'relay':proof.copy(),'fixture':'External loopback IPv6 relay; real official Wave lobby responses/token, endpoints queued until current target installed. Not Internet IPv6.'};break
  if seen and not v.get('active'):result={'passed':False,'state':v,'relay':proof.copy(),'fixtureErrors':relay_error};break
  time.sleep(.25)
 if result is None:result={'passed':False,'observationCap':True,'state':v,'relay':proof.copy(),'fixtureErrors':relay_error}
 print(json.dumps(result,indent=2),flush=True);(Q/'ipv6-wave-result.json').write_text(json.dumps(result,indent=2))
finally:
 try:
  print('Return requested',l.ev("PcMultiplayerSession.requestReturn('Verified connection check finished');true"),flush=True)
 except Exception as e:print('Return observer',type(e).__name__,flush=True)
 stop.set();thread.join(3)
 print('Relay stopped',proof,relay_error,flush=True)
