from pathlib import Path
import importlib.util,json,re,time
Q=Path('work/mp-connect-128');s=importlib.util.spec_from_file_location('t',Q/'android-checks.py');t=importlib.util.module_from_spec(s);s.loader.exec_module(t);l=t.l
for host,label in [('127.0.0.1:22128','ipv4-refused'),('[::1]:22128','ipv6-refused')]:
 generation=l.native()['landingGeneration'];code="(()=>{document.getElementById('player-name').value=AndroidMultiplayer.getPlayerBaseName();const ok=start(['--join="+host+"','--window','--resolution='+innerWidth+'x'+innerHeight,'--noshadows']);if(ok)AndroidMultiplayer.landingSessionStarted("+json.dumps(generation)+");return ok;})()";assert l.ev(code)
 started=time.time();end=started+25;state=None
 while time.time()<end:
  try:
   state=l.ev("JSON.stringify({phase:PcMultiplayerSession.phase,notice:document.getElementById('notice').textContent,active:PcMultiplayerSession.active,sockets:PcMultiplayerSession.report().sockets})")
   if state and state['phase']=='lobby' and state['notice']:break
  except Exception:pass
  time.sleep(.15)
 else:raise RuntimeError('Failed endpoint did not return')
 t.save(label,state);t.check(label+' returns actual TCP failure before handshake timeout','Failed to open connection' in state['notice'] and 'AwaitingInitial' not in state['notice'] and not state['active'] and not state['sockets'],state)
 t.check(label+' includes Android connection cause','Connect failed (' in state['notice'],state['notice']);(Q/(label+'.png')).write_bytes(l.ui.adb('exec-out','screencap','-p'))
 t.check(label+' bounded completion',time.time()-started<12,round(time.time()-started,2))
l.ui.adb('shell','svc','data','enable');l.ui.adb('shell','svc','wifi','disable')
try:
 end=time.time()+25
 while time.time()<end:
  c=l.ui.adb('shell','dumpsys','connectivity').decode();active=re.search(r'Active default network: (\d+)',c)
  agent=re.search(r'NetworkAgentInfo\{network\{'+active[1]+r'\}[\s\S]*?nc\{\[ Transports: ([A-Z|]+) Capabilities: ([^\]]+)',c) if active else None
  if agent and agent[1]=='CELLULAR' and 'VALIDATED' in agent[2]:break
  time.sleep(.3)
 else:raise RuntimeError('No validated emulator cellular default')
 (Q/'cellular-connectivity.txt').write_text(c);t.check('Validated emulated cellular default',True,active[1]);l.ev('PcNativeLobby.refresh();true')
 end=time.time()+20
 while time.time()<end:
  listing=l.ev('JSON.stringify(PcLobbyUi.snapshot())')
  if listing and not listing['loading']:break
  time.sleep(.2)
 t.check('Public room list still loads on emulated cellular',bool(listing and not listing['error'] and listing['games']),len(listing.get('games',[])));t.save('cellular-lobby',listing)
 t.join('10.0.2.2:22122','cellular-ipv4-after-failure');t.leave('cellular-ipv4-after-failure');t.join('[::1]:22127','cellular-ipv6-after-failure');t.leave('cellular-ipv6-after-failure')
finally:
 before=json.loads((Q/'network-before.json').read_text());l.ui.adb('shell','svc','wifi','enable' if before['wifi_on']=='1' else 'disable');l.ui.adb('shell','svc','data','enable' if before['mobile_data']=='1' else 'disable');(Q/'network-restored.json').write_text(json.dumps(before))
