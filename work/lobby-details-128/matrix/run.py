from pathlib import Path
import sys,json,time
R=Path.cwd();Q=R/'work/lobby-details-128/matrix';sys.path.insert(0,str(R/'work/mp-room-122'));import live122 as l
import routes122;routes122.DEADLINE=float('inf');l.ui.OUT=Q
DEADLINE=time.monotonic()+420
results=[]
def state():return l.ev("JSON.stringify({phase:PcMultiplayerSession.phase,active:PcMultiplayerSession.active,notice:document.getElementById('notice')?.textContent,audit:JSON.parse(sessionStorage.getItem('matrix-current')||'null'),sockets:PcMultiplayerSession.report().sockets})")
def landing():
 end=min(DEADLINE,time.monotonic()+15)
 while time.monotonic()<end:
  try:
   v=l.ev("JSON.stringify({phase:PcMultiplayerSession.phase,active:PcMultiplayerSession.active,ready:typeof PcLobbyHttp})")
   if v and v['phase']=='lobby' and not v['active'] and v['ready']=='object':return
  except RuntimeError:pass
  time.sleep(.2)
 raise RuntimeError('Landing fixture not ready')
l.ui.tap('Multiplayer');landing()
SETUP=r'''(()=>{const mode=MODE;sessionStorage.setItem('matrix-current',JSON.stringify({mode,events:[]}));let queue=[];const save=row=>{let a=JSON.parse(sessionStorage.getItem('matrix-current'));a.events.push({at:Date.now(),...row});sessionStorage.setItem('matrix-current',JSON.stringify(a));};const receive=PcLobbyHttp.receive;PcLobbyHttp.receive=function(...args){try{let x=JSON.parse(atob(args[3]));if(Array.isArray(x.connections)||x.code){queue.push(args);save({kind:'queued',id:args[0],status:args[1],count:x.connections?.length,code:x.code});return true;}}catch{}return receive.apply(this,args);};globalThis.matrixRelease=()=>{let pending=queue;queue=[];pending.sort((a,b)=>a[0]-b[0]);if(mode==='reverse')pending.reverse();for(let i=0;i<pending.length;i++){let args=pending[i],c={type:'tcp:ip4',host:'10.0.2.2',port:22122};let x={connections:[c],joinToken:''};if(mode==='empty4'&&i===0)x.connections=[];if(mode==='empty4'&&i===1)c={type:'tcp:ip6',host:'::1',port:22127},x.connections=[c];if(mode==='empty6'&&i===1)x.connections=[];if(mode==='gns')c.type='gns:ip4';if(mode==='invalid')c.type='udp:ip4';if(mode==='missing-host')c.host='';args[1]=200;if(mode==='http404'){args[1]=404;x={code:'GAME_NOT_FOUND',message:'Game not found'};}args[3]=btoa(JSON.stringify(x));args[4]='';const accepted=receive.apply(PcLobbyHttp,args);save({kind:'delivered',id:args[0],status:args[1],count:x.connections?.length,type:x.connections?.[0]?.type,accepted});if(mode==='duplicate')save({kind:'duplicate',id:args[0],accepted:receive.apply(PcLobbyHttp,args)});}return pending.length;};const message=PcMultiplayerSession.message;PcMultiplayerSession.message=function(s){if(/No supported|Failed to join|Establishing connection|NET_ACCEPTED/.test(s))save({kind:'native',text:String(s).slice(0,1100)});return message.apply(this,arguments);};const ok=start(['--lobbyjoin=acfc4849-f34d-4dcb-9a40-bc23d0072bf9','--window','--resolution='+innerWidth+'x'+innerHeight,'--noshadows']);if(ok)AndroidMultiplayer.landingSessionStarted(GENERATION);return ok;})()'''
cases=[('baseline','room'),('empty6','room'),('empty4','room'),('gns','No supported connection details'),('invalid','Invalid or unrecognized response'),('duplicate','room'),('reverse','room'),('http404','Returned Error'),('missing-host','No supported connection details')]
for mode,expected in cases:
 if time.monotonic()>DEADLINE:raise RuntimeError('Matrix time cap reached')
 landing();generation=l.native()['landingGeneration'];assert generation
 code=SETUP.replace('MODE',json.dumps(mode)).replace('GENERATION',json.dumps(generation));assert l.ev(code)
 seen=False;released=False;end=min(DEADLINE,time.monotonic()+35);v=None;success=False
 try:
  while time.monotonic()<end:
   v=state()
   if not v:time.sleep(.2);continue
   seen=seen or v['active'];events=(v.get('audit')or{}).get('events',[])
   if not released and sum(x.get('kind')=='queued' for x in events)>=2:
    assert l.ev('matrixRelease()')==2;released=True
   if v['phase']=='room':
    success=expected=='room';(Q/(mode+'-native-room.json')).write_text(json.dumps(l.state(),indent=2));break
   if seen and not v['active']:
    success=expected in v.get('notice','');break
   time.sleep(.15)
  row={'mode':mode,'expected':expected,'passed':success,'state':v,'controlledFixture':True};results.append(row);(Q/(mode+'.json')).write_text(json.dumps(row,indent=2));(Q/'results.json').write_text(json.dumps(results,indent=2));print(json.dumps({'mode':mode,'passed':success,'phase':v.get('phase') if v else None,'notice':v.get('notice') if v else None}),flush=True)
  if mode in ['gns','invalid','http404','missing-host']:(Q/(mode+'.png')).write_bytes(l.ui.adb('exec-out','screencap','-p'))
 finally:
  if v and v.get('active'):l.ev("PcMultiplayerSession.requestReturn('Controlled lobby diagnostic complete');true")
 if mode=='baseline' and not success:raise RuntimeError('Private signed-lobby fixture invalid; other cases not run')
 if not success:raise RuntimeError('Unexpected outcome: '+mode)
print('Controlled matrix completed',len(results),'cases',flush=True)
