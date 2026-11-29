"""Private, unlisted desktop4.7 host fixture. Never uses the user's config."""
from pathlib import Path
import json,subprocess,socket,time,sys
root=Path(__file__).resolve().parent/'private-host'
config=root/'configdir';(config/'autohost').mkdir(parents=True,exist_ok=True)
assert not any('..' in str(p) for p in [config])
(config/'config').write_text(('[General]\nplayerName=Room Host\nlobbyserver=https://127.0.0.1:9/lobby\ngameserver_port=22122\nportMapping=0\nhostingChatDefault=true\nprefer_ipv6=false\n').replace('hostingChatDefault=true','hostingChatDefault=false' if '--restricted' in sys.argv else 'hostingChatDefault=true'),encoding='utf-8')
settings={'locked':{'teams':False,'position':False,'power':True,'alliances':True,'bases':True,'spectators':False},
 'challenge':{'map':('EMAG_FFA' if '--custom' in sys.argv else 'Sk-Mountain'),'maxPlayers':4,'scavengers':0,'alliances':2,'powerLevel':1,'bases':3,
 'name':'Private MP122 Test','techLevel':1,'spectatorHost':True,'openSpectatorSlots':2,'blindMode':'none'},
 'player_0':{'team':0},'player_1':{'team':1,'ai':'Cobra.js','difficulty':'Easy'},'player_2':{'position':2,'team':2,'ai':'Cobra.js','difficulty':'Easy'},'player_3':{'position':3,'team':3,'ai':'Cobra.js','difficulty':'Easy'}}
if '--locked' in sys.argv:settings['locked'].update(teams=True,position=True)
(config/'autohost'/'mobile-room').write_text(json.dumps(settings),encoding='utf-8')
exe=Path('C:/Program Files/Warzone 2100/bin/warzone2100.exe')
args=[str(exe),'--configdir='+str(config),'--autohost=mobile-room','--gameport=22122','--portmapping=0',
 '--startplayers=1','--headless','--nosound','--enablecmdinterface','--enablelobbyslashcmd','--debug=net','--debug=warning','--flush-debug-stderr']
if '--startable' not in sys.argv:args.append('--autohost-not-ready')
if '--restricted' in sys.argv:args.append('--host-chat-config=quickchat')
stdout=(root/'stdout.log').open('wb');stderr=(root/'stderr.log').open('wb')
startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=0
process=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=stdout,stderr=stderr,startupinfo=startup,creationflags=subprocess.CREATE_NO_WINDOW)
(root/'pid.json').write_text(json.dumps({'pid':process.pid,'configdir':str(config),'port':22122,'lobby':'https://127.0.0.1:9/lobby'}))
deadline=time.monotonic()+40
while time.monotonic()<deadline:
 if process.poll() is not None:raise RuntimeError('Fixture exited '+str(process.returncode)+'; inspect stderr.log')
 try:
  with socket.create_connection(('127.0.0.1',22122),timeout=.5):break
 except OSError:time.sleep(.2)
else:raise RuntimeError('Private fixture did not listen; inspect logs')
print(json.dumps({'hostReady':True,'pid':process.pid,'port':22122,'privateLobby':True,'userConfigUntouched':True}),flush=True)
try:
 for line in sys.stdin:
  command=line.strip()
  if command=='stop':process.terminate();break
  if command not in {'shutdown now','set host ready 0','set host ready 1','set chat allow all','set chat quickchat all'} and not command.startswith('chat bcast '):
   print('Rejected unapproved fixture command',flush=True);continue
  process.stdin.write((command+'\n').encode());process.stdin.flush();print('Host command sent: '+command,flush=True)
  if command=='shutdown now':break
finally:
 if process.poll() is None:
  try:process.stdin.write(b'shutdown now\n');process.stdin.flush();process.wait(timeout=10)
  except (OSError,subprocess.TimeoutExpired):process.terminate()
 stdout.close();stderr.close()
