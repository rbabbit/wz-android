import sys,json,time,io
from PIL import Image
sys.path.insert(0,'qa/notifications-live-100');import check100 as q,fastqa as f
q.ui.wait('PRIVATE',12);q.ui.tap('Join PRIVATE NOTIFICATIONS100 · player');f.wait("document.getElementById('warzone-game-frame')?.contentWindow?.PcMultiplayerNative?.room?.ready",40);q.ui.tap('READY');f.wait("document.getElementById('warzone-game-frame')?.contentWindow?.PcMultiplayerNative?.state?.gameTime>3000",55)
end=time.monotonic()+22
while time.monotonic()<end:
 data=q.adb('exec-out','screencap','-p');im=Image.open(io.BytesIO(data)).convert('RGB')
 if max(im.getextrema()[i][1] for i in range(3))>20:(q.O/'31-delivery-compact-mp.png').write_bytes(data);im.thumbnail((1400,1000));im.save(q.O/'31-delivery-compact-mp.jpg');print('Physical screen painted',flush=True);break
 time.sleep(1)
else:q.shot('31-delivery-compact-mp-black');print('Physical MP view remains black',flush=True)
print(q.evaluate("(()=>{let f=document.getElementById('warzone-game-frame'),s=getComputedStyle(f);return JSON.stringify({phase:PcMultiplayerSession.phase,frame:f.getBoundingClientRect().toJSON(),display:s.display,visibility:s.visibility,opacity:s.opacity,root:window.WarzoneCommandWheel?.report?.(),body:document.body.innerText.slice(-500)});})()"),flush=True)
(q.O/'private-host2/stop.request').write_text('Owned host disconnect verification.\n');f.wait("PcMultiplayerSession.phase!=='game'",35);q.ui.wait('Host connection',25);q.shot('33-delivery-disconnect-notice');print('Final disconnect message shown',flush=True)
