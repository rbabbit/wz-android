"""Unlisted desktop4.7 T1 fixture, using the retained authored Firefight map."""
from pathlib import Path
import json,subprocess,shutil,socket,time,sys
Q=Path(__file__).resolve().parent; root=Q/'private-host'; config=root/'configdir'
(config/'autohost').mkdir(parents=True,exist_ok=True);(config/'maps').mkdir(exist_ok=True)
shutil.copy2('C:/timerApp/fresh-github-0994-20261119/vendor/challenge-099/original/maps/firefight.wz',config/'maps/firefight.wz')
(config/'config').write_text('[General]\nplayerName=VTOL QA Host\nlobbyserver=https://127.0.0.1:9/lobby\ngameserver_port=22252\nportMapping=0\nhostingChatDefault=true\nprefer_ipv6=false\n')
settings={'locked':{'teams':False,'position':False,'power':True,'alliances':True,'bases':True,'spectators':False},
 'challenge':{'map':'DA-firefight1x1b','maxPlayers':2,'scavengers':0,'alliances':2,'powerLevel':2,'bases':3,
 'name':'Private Settings size155 T1','techLevel':1,'spectatorHost':True,'openSpectatorSlots':1},
 'player_0':{'team':0},'player_1':{'position':1,'team':1,'ai':'Cobra.js','difficulty':'Easy'}}
(config/'autohost/mobile-vtol141').write_text(json.dumps(settings))
args=['C:/Program Files/Warzone 2100/bin/warzone2100.exe','--configdir='+str(config),'--autohost=mobile-vtol141','--gameport=22252',
 '--portmapping=0','--startplayers=1','--headless','--nosound','--enablecmdinterface','--debug=net','--debug=warning','--flush-debug-stderr']
stdout=(root/'stdout.log').open('wb');stderr=(root/'stderr.log').open('wb')
startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=0
p=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=stdout,stderr=stderr,startupinfo=startup,creationflags=subprocess.CREATE_NO_WINDOW)
(root/'pid.json').write_text(json.dumps({'pid':p.pid,'port':22252,'private':True,'techLevel':1,'map':'DA-firefight1x1b'}))
end=time.monotonic()+35
while time.monotonic()<end:
 if p.poll() is not None:raise RuntimeError('Host exited; inspect private-host logs')
 try:
  with socket.create_connection(('127.0.0.1',22252),timeout=.3):break
 except OSError:time.sleep(.2)
else:raise RuntimeError('Host did not listen')
print(json.dumps({'hostReady':True,'pid':p.pid,'port':22252}),flush=True)
try:
 for line in sys.stdin:
  if line.strip()=='stop':break
finally:
 if p.poll() is None:p.terminate();p.wait(timeout=10)
 stdout.close();stderr.close()
