from pathlib import Path
import sys,time,json
r=Path.cwd();q=r/'work/lobby-details-128';sys.path.insert(0,str(r/'work/mp-room-122'));import live122 as l
code=r'''(()=>{sessionStorage.setItem('ipv6-wave-audit','[]');const record=row=>{let a=JSON.parse(sessionStorage.getItem('ipv6-wave-audit')||'[]');a.push({at:Date.now(),...row});sessionStorage.setItem('ipv6-wave-audit',JSON.stringify(a));};const old=PcLobbyHttp.receive;PcLobbyHttp.receive=function(id,status,headers,body,error){try{let x=JSON.parse(atob(body));if(Array.isArray(x.connections)&&x.connections.length){record({kind:'relay-fixture',status,host:x.connections[0].host,port:x.connections[0].port,originalTypes:x.connections.map(c=>c.type),tokenRetained:true});for(const c of x.connections){c.host='::1';c.port=22127;c.type='tcp:ip6';}body=btoa(JSON.stringify(x));}}catch(e){record({fixtureError:String(e)});}return old.call(this,id,status,headers,body,error);};let row=PcLobbyUi.snapshot().games.find(g=>g.name==='Arc-Mw Mod v160');if(!row)throw Error('Wave not listed');record({kind:'target',name:row.name,id:row.id});return PcNativeLobby.join(row.id);})()'''
print('Dynamic IPv6 lobby join started',l.ev(code),flush=True)
end=time.time()+50;seenActive=False;target=q/'relay-current-target.json'
while time.time()<end:
 v=l.ev("JSON.stringify({phase:PcMultiplayerSession.phase,active:PcMultiplayerSession.active,audit:JSON.parse(sessionStorage.getItem('ipv6-wave-audit')||'[]'),errors:PcMultiplayerSession.report().errors})")
 if not v:time.sleep(.2);continue
 seenActive=seenActive or v['active']
 route=next((x for x in v['audit'] if x.get('host') and x.get('port')),None)
 if route and not target.exists():target.write_text(json.dumps({'host':route['host'],'port':route['port']}))
 (q/'ipv6-wave-dynamic-audit.json').write_text(json.dumps(v,indent=2))
 if v['phase']=='room':
  s=l.state();(q/'ipv6-wave-dynamic-room.json').write_text(json.dumps(s,indent=2));(q/'ipv6-wave-dynamic-room.png').write_bytes(l.ui.adb('exec-out','screencap','-p'));print(json.dumps({'accepted':True,'phase':v['phase'],'map':s.get('native',{}).get('mapName'),'audit':v['audit']}),flush=True);break
 if seenActive and not v['active']:print(json.dumps(v),flush=True);break
 time.sleep(.2)
else:print('Bounded check ended',json.dumps(v),flush=True)
print('leave',l.ev("PcMultiplayerSession.requestReturn('IPv6 lobby check complete');true"),flush=True)
