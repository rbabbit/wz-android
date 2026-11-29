from pathlib import Path
import sys,time,json
r=Path.cwd();q=r/'work/lobby-details-128';sys.path.insert(0,str(r/'work/mp-room-122'));import live122 as l
code=r'''(()=>{sessionStorage.setItem('ipv6-wave-audit','[]');const record=row=>{let a=JSON.parse(sessionStorage.getItem('ipv6-wave-audit')||'[]');a.push({at:Date.now(),...row});sessionStorage.setItem('ipv6-wave-audit',JSON.stringify(a));};const old=PcLobbyHttp.receive;PcLobbyHttp.receive=function(id,status,headers,body,error){try{let x=JSON.parse(atob(body));if(Array.isArray(x.connections)&&x.connections.length){record({kind:'relay-fixture',status,originalTypes:x.connections.map(c=>c.type),tokenRetained:true});for(const c of x.connections){if(c.host!=='78.56.24.67'||c.port!==2102)throw Error('Relay target changed');c.host='::1';c.port=22127;c.type='tcp:ip6';}body=btoa(JSON.stringify(x));}}catch(e){record({fixtureError:String(e)});}return old.call(this,id,status,headers,body,error);};let row=PcLobbyUi.snapshot().games.find(g=>g.name==='Arc-Mw Mod v160');if(!row)throw Error('Wave not listed');record({kind:'target',name:row.name,id:row.id});return PcNativeLobby.join(row.id);})()'''
print('Lobby IPv6 relay join started',l.ev(code),flush=True)
end=time.time()+50
while time.time()<end:
 s=l.state();(q/'ipv6-wave-lobby-state.json').write_text(json.dumps(s,indent=2))
 if s.get('phase')=='room' and s.get('native',{}).get('ready'):
  print(json.dumps({'phase':s['phase'],'map':s['native'].get('mapName'),'accepted':True,'fixture':l.ev("sessionStorage.getItem('ipv6-wave-audit')")}),flush=True);(q/'ipv6-wave-lobby-room.png').write_bytes(l.ui.adb('exec-out','screencap','-p'));break
 if s.get('phase')=='lobby':print(json.dumps(s)[:1800],flush=True);break
 time.sleep(.3)
else:print('Bounded attempt expired',json.dumps(s)[:1000],flush=True)
print('leave',l.ev("PcMultiplayerSession.requestReturn('IPv6 lobby audit complete');true"),flush=True)
