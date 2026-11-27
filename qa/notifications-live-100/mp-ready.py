import sys,json
sys.path.insert(0,'qa/notifications-live-100');import check100 as q,fastqa as f
q.ui.tap('Join PRIVATE NOTIFICATIONS100 · player');f.wait("document.getElementById('warzone-game-frame')?.contentWindow?.PcMultiplayerNative?.room?.ready",50);q.shot('08-real-private-mp-room');print(q.ui.labels()[-22:]);print(q.evaluate("JSON.stringify({phase:PcMultiplayerSession.phase,room:document.getElementById('warzone-game-frame').contentWindow.PcMultiplayerNative.room})"))
