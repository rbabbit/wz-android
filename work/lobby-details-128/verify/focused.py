from pathlib import Path
import sys,time,json,importlib.util
R=Path.cwd();Q=R/'work/lobby-details-128/verify';spec=importlib.util.spec_from_file_location('t',R/'work/mp-connect-128/android-checks.py');t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t);t.Q=Q;l=t.l;l.ui.OUT=Q
import routes122;routes122.DEADLINE=float('inf')
version=l.ui.adb('shell','dumpsys','package','com.rbabbit.warzonetowers.lab').decode();assert 'versionName=0.99.128' in version
apkpath=l.ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().removeprefix('package:');sha=l.ui.adb('shell','sha256sum',apkpath).decode().split()[0];t.check('Installed APK matches approved published128',sha=='eb1d0a512b9cefb3ee28f8da743d2c18833604f190f2ddb5bef510c87591e437',sha)
before=routes122.native('ipv6-relay-state')['accepted'];t.join('[::1]:22127','verified-ipv6-private')
after=routes122.native('ipv6-relay-state');t.check('Actual Android IPv6 TCP connection accepted',after['accepted']>before,after)
l.ev("(()=>{const i=document.getElementById('mp-room-chat-input');i.value='Verified IPv6 audit';i.dispatchEvent(new Event('input',{bubbles:true}));document.getElementById('mp-room-chat-send').click();return true;})()")
end=time.time()+8;text=''
while time.time()<end:
 text=l.ev("document.getElementById('mp-room-chat-log').innerText")
 if text and 'Verified IPv6 audit' in text:break
 time.sleep(.2)
t.check('Native private-room IPv6 chat echo',bool(text and 'Verified IPv6 audit' in text));t.save('verified-ipv6-chat',text);t.leave('verified-ipv6-private')
t.join('10.0.2.2:22122','verified-ipv4-private');t.leave('verified-ipv4-private')
# A controlled empty reply recreates the reported native symptom without contacting a game host.
code=r'''(()=>{sessionStorage.setItem('verify-empty-details','[]');const receive=PcLobbyHttp.receive;PcLobbyHttp.receive=function(id,status,headers,body,error){try{const x=JSON.parse(atob(body));if(Array.isArray(x.connections)){let a=JSON.parse(sessionStorage.getItem('verify-empty-details'));a.push({status,originalCount:x.connections.length,injectedCount:0});sessionStorage.setItem('verify-empty-details',JSON.stringify(a));x.connections=[];body=btoa(JSON.stringify(x));}}catch{}return receive.call(this,id,status,headers,body,error);};const row=PcLobbyUi.snapshot().games.find(g=>g.name==='EMAG FFA [4p]');if(!row)throw Error('Expected control room absent');return PcNativeLobby.join(row.id);})()'''
t.check('Controlled empty-detail join started',l.ev(code));end=time.time()+25;seen=False;state=None
while time.time()<end:
 state=l.ev("JSON.stringify({phase:PcMultiplayerSession.phase,active:PcMultiplayerSession.active,notice:document.getElementById('notice')?.textContent,replies:JSON.parse(sessionStorage.getItem('verify-empty-details')||'[]'),sockets:PcMultiplayerSession.report().sockets})")
 if state:
  seen=seen or state.get('active',False)
  if seen and not state.get('active'):break
 time.sleep(.2)
t.save('controlled-empty-details',state)
t.check('Exact screenshot error reproduced by empty lobby replies',bool(state and 'No supported connection details' in state.get('notice','')),state)
t.check('Empty-details failure returns to usable lobby',state['phase']=='lobby' and not state['active'] and not state['sockets'])
(Q/'controlled-empty-details.png').write_bytes(l.ui.adb('exec-out','screencap','-p'))
print('Focused exact-APK checks finished',flush=True)
