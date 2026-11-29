from pathlib import Path
import sys,json,time
r=Path.cwd();sys.path.insert(0,str(r/'work/mp-room-122'));import live122 as l
l.ui.tap('Multiplayer')
end=time.time()+15
while time.time()<end:
 try:
  v=l.ev("JSON.stringify({ready:typeof PcLobbyHttp,phase:globalThis.PcMultiplayerSession?.phase,games:globalThis.PcLobbyUi?.snapshot().games?.length})")
  if v and v.get('ready')=='object' and v.get('games'):print(json.dumps(v));break
 except Exception:pass
 time.sleep(.3)
else:raise RuntimeError('Landing not ready')
code=r'''(()=>{const store=row=>{let rows=[];try{rows=JSON.parse(sessionStorage.getItem('join-audit')||'[]');}catch{}rows.push({at:Date.now(),...row});sessionStorage.setItem('join-audit',JSON.stringify(rows.slice(-60)));};sessionStorage.setItem('join-audit','[]');const old=PcLobbyHttp.receive;PcLobbyHttp.receive=function(id,status,headers,body,error){try{const x=JSON.parse(atob(body));if('connections' in x||'code' in x)store({kind:'http',status,error,keys:Object.keys(x),connections:x.connections?.map(c=>({type:c.type,hostPresent:!!c.host,port:c.port})),code:x.code});}catch{}return old.apply(this,arguments);};const message=PcMultiplayerSession.message;PcMultiplayerSession.message=function(value){if(/Gathering connection details|Failed to join|Establishing connection|No supported connection/.test(value))store({kind:'native',text:String(value).slice(0,1200)});return message.apply(this,arguments);};const row=PcLobbyUi.snapshot().games.find(r=>r.name==='Arc-Mw Mod v160');if(!row)throw Error('Wave room not listed');store({kind:'target',name:row.name,id:row.id,types:row.connections});return PcNativeLobby.join(row.id);})()'''
print('join start',l.ev(code))
q=r/'work/lobby-details-128';deadline=time.time()+55;seenActive=False
while time.time()<deadline:
 v=l.ev("JSON.stringify({phase:PcMultiplayerSession.phase,active:PcMultiplayerSession.active,notice:document.getElementById('notice')?.textContent,audit:JSON.parse(sessionStorage.getItem('join-audit')||'[]')})")
 if v:
  seenActive=seenActive or bool(v.get('active'))
  (q/'wave-observed.json').write_text(json.dumps(v,indent=2))
  if v.get('phase')=='room' or seenActive and not v.get('active'):
   print(json.dumps(v,indent=2));break
 time.sleep(.4)
else:print(json.dumps(v,indent=2));print('Bounded observation ended')
(q/'wave-observed.png').write_bytes(l.ui.adb('exec-out','screencap','-p'))
