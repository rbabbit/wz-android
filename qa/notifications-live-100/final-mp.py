import check100 as q,fastqa as f,time,json
q.ui.tap('OK');q.ui.tap('Back to previous page');q.ui.wait('Home, Warzone');q.ui.tap('Multiplayer');q.ui.wait('REFRESH',20)
q.evaluate((q.O/'private-directory4.js').read_text());q.evaluate('refreshPcLobby();true');q.ui.wait('PRIVATE',20);q.ui.tap('Join PRIVATE NOTIFICATIONS100 · player')
f.wait("document.getElementById('warzone-game-frame')?.contentWindow?.PcMultiplayerNative?.room?.ready",45);q.ui.tap('READY')
f.wait("document.getElementById('warzone-game-frame')?.contentWindow?.PcMultiplayerNative?.state?.gameTime>3000",65);q.shot('43-final-mp-game')
q.adb('shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p','com.rbabbit.warzonetowers.lab','--es','id','finalgeometry','--es','geometry100','1');time.sleep(.3)
result=q.adb('shell','cat','/sdcard/Android/data/com.rbabbit.warzonetowers.lab/files/cw-qa-finalgeometry.json');(q.O/'final-mp-geometry.json').write_bytes(result);print(result.decode(),flush=True)
