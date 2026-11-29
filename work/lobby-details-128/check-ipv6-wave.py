from pathlib import Path
import sys,time,json
r=Path.cwd();q=r/'work/lobby-details-128';sys.path.insert(0,str(r/'work/mp-room-122'));import live122 as l
before=l.native('ipv6-relay-state') if False else None
import routes122;routes122.DEADLINE=float('inf');print('relay before',routes122.native('ipv6-relay-state'))
print('start',l.ev("(()=>{const ok=start(['--join=[::1]:22127','--window','--resolution='+innerWidth+'x'+innerHeight,'--noshadows']);if(ok)AndroidMultiplayer.landingSessionStarted("+json.dumps(l.native()['landingGeneration'])+");return ok;})()"))
end=time.time()+50
while time.time()<end:
 s=l.state();(q/'ipv6-wave-state.json').write_text(json.dumps(s,indent=2))
 if s.get('phase')=='room' and s.get('native',{}).get('ready'):
  print(json.dumps({'phase':s['phase'],'map':s['native'].get('mapName'),'nativeAccepted':s['native']['ready'],'relay':routes122.native('ipv6-relay-state')}));(q/'ipv6-wave-room.png').write_bytes(l.ui.adb('exec-out','screencap','-p'));break
 if s.get('phase')=='lobby':print(json.dumps(s)[:1400]);break
 time.sleep(.3)
else:print('Observation cap',json.dumps(s)[:1400])
print('leave',l.ev("PcMultiplayerSession.requestReturn('IPv6 connection audit complete');true"))
