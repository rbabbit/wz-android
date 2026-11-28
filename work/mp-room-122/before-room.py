from pathlib import Path
import sys,json,time
r=Path.cwd();q=r/'work/mp-room-122';sys.path.insert(0,str(q));import routes122 as routes
sys.path.insert(0,str(r/'work/quick-services-109'));import live109
ui=routes.ui;ui.OUT=q
ui.wait('Multiplayer',10);ui.tap('Multiplayer');s=routes.wait(lambda s:'MultiplayerActivity' in s['activity']);print('MP',s['activity'])
print(live109.evaluate('JSON.stringify({room:typeof PcMultiplayerRoomUI,session:typeof PcMultiplayerSession,keys:Object.keys(PcMultiplayerSession)})'))
