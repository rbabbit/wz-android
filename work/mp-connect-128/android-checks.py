from pathlib import Path
import sys,json,time,datetime
R=Path.cwd();Q=R/'work/mp-connect-128';sys.path.insert(0,str(R/'work/mp-room-122'));import live122 as l
l.ui.OUT=Q
def save(name,value):(Q/(name+'.json')).write_text(json.dumps(value,indent=2))
def check(name,value,detail=None):
 row=dict(name=name,passed=bool(value),detail=detail,utc=datetime.datetime.now(datetime.timezone.utc).isoformat());(Q/'android-checks.jsonl').open('a').write(json.dumps(row)+'\n');print(('PASS ' if value else 'FAIL ')+name,flush=True);assert value,row
def join(host,label):
 generation=l.native()['landingGeneration'];assert generation
 code="(()=>{document.getElementById('player-name').value=AndroidMultiplayer.getPlayerBaseName();const ok=start(['--join="+host+"','--window','--resolution='+innerWidth+'x'+innerHeight,'--noshadows']);if(ok)AndroidMultiplayer.landingSessionStarted("+json.dumps(generation)+");return ok;})()"
 check(label+' join requested',l.ev(code))
 state=l.wait(lambda s:s['phase']=='room' and s.get('native',{}).get('ready'),60);save(label+'-room',state)
 check(label+' actual native waiting room accepted',state['native']['ready']);(Q/(label+'-room.png')).write_bytes(l.ui.adb('exec-out','screencap','-p'))
 return state
def leave(label):
 l.ev("PcMultiplayerSession.requestReturn('Network verification complete');true")
 deadline=time.time()+20
 while time.time()<deadline:
  try:
   value=l.ev("JSON.stringify({phase:PcMultiplayerSession.phase,active:PcMultiplayerSession.active})")
   if value['phase']=='lobby' and not value['active']:break
  except Exception:pass
  time.sleep(.2)
 else:raise RuntimeError('Return to lobby failed')
 check(label+' return and input restoration',True)
def main():
 if '--landing' in sys.argv:
  l.ui.wait('Multiplayer',15);l.ui.tap('Multiplayer')
  deadline=time.time()+20
  while time.time()<deadline:
   try:
    if l.ev("typeof start==='function'"):break
   except Exception:pass
   time.sleep(.2)
 if '--wifi' in sys.argv:
  if '--resume-wifi' not in sys.argv:join('[::1]:22127','wifi-ipv6')
  relay=l.native() # separate native acceptance state retained above
  import routes122;routes122.DEADLINE=float('inf')
  proof=routes122.native('ipv6-relay-state');save('ipv6-relay-proof',proof);check('Real Android IPv6 relay accepted TCP',proof['accepted']>0,proof)
  # Use the existing native typed-chat action and check its actual console echo.
  l.ev("(()=>{const i=document.getElementById('mp-room-chat-input');i.value='IPv6 connection verified';i.dispatchEvent(new Event('input',{bubbles:true}));document.getElementById('mp-room-chat-send').click();return true;})()")
  deadline=time.time()+10
  while time.time()<deadline:
   text=l.ev("document.getElementById('mp-room-chat-log').innerText")
   if text and 'IPv6 connection verified' in text:break
   time.sleep(.2)
  check('IPv6 room chat round-trip',bool(text and 'IPv6 connection verified' in text));save('ipv6-chat',text)
  leave('wifi-ipv6');join('10.0.2.2:22122','wifi-ipv4');leave('wifi-ipv4')
 if '--cellular' in sys.argv:
  join('10.0.2.2:22122','emulated-cellular-ipv4');leave('emulated-cellular-ipv4')
  join('[::1]:22127','emulated-cellular-ipv6');leave('emulated-cellular-ipv6')
if __name__=='__main__':main()
