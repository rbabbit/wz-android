import sys,time,json
sys.path.insert(0,'qa/notifications-live-100');import check100 as q,fastqa as f
q.ui.tap('READY');f.wait("(()=>{let n=document.getElementById('warzone-game-frame')?.contentWindow?.PcMultiplayerNative?.state;return n?.phase==='game'&&n.gameTime>1000&&n.rendered;})()",75);q.shot('09-real-mp-native-game');print(q.evaluate("JSON.stringify(document.getElementById('warzone-game-frame').contentWindow.PcMultiplayerNative.state)"),flush=True)
