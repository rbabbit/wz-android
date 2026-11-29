from pathlib import Path
import sys,json,time
R=Path.cwd();Q=R/'work/direct-data-130';sys.path.insert(0,str(R/'work/mp-room-122'));import live122 as l
name=sys.argv[1] if len(sys.argv)>1 else 'offline-quick'
end=time.monotonic()+40;x=None
while time.monotonic()<end:
 try:
  x=l.ev("JSON.stringify({url:location.href,ready:window.QuickTowers?.report?.(),music:window.WarzoneMusic?.report?.(),maze:window.MazeEscort?.report?.(),loaded:!!window.LaunchedModule})")
  if x and (x.get('ready') or x.get('maze') or x.get('loaded')):break
 except RuntimeError:pass
 time.sleep(.3)
(Q/(name+'-native.json')).write_text(json.dumps(x,indent=2));(Q/(name+'.png')).write_bytes(l.ui.adb('exec-out','screencap','-p'));print(json.dumps(x)[:3500])
