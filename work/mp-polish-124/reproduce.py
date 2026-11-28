from pathlib import Path
import sys,json,time
R=Path.cwd();Q=R/'work/mp-polish-124';sys.path.insert(0,str(R/'work/mp-room-122'));import live122 as l
l.ui.OUT=Q
l.ui.wait('Multiplayer',15);l.ui.tap('Multiplayer');time.sleep(1)
s=l.ev('JSON.stringify({snapshot:PcLobbyUi.snapshot(),request:PcLobbyUi.requestState()})');(Q/'before-lobby-state.json').write_text(json.dumps(s,indent=2));print(json.dumps({'listed':len(s['snapshot']['games']),'unknown':sum(x['players']['current'] is None for x in s['snapshot']['games']),'filter':s['snapshot']['hideEmpty']}));l.shot('before-browser')
print('resume-skip',l.ev('PcNativeLobby.resume()'))
