from pathlib import Path
import socket,select,json,time
q=Path('work/lobby-details-128');target=q/'relay-current-target.json'
if target.exists():raise RuntimeError('Choose a fresh fixture target record')
listener=socket.socket();listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);listener.bind(('127.0.0.1',22122));listener.listen(1);listener.settimeout(70);print('Dynamic Wave relay ready',flush=True)
client,_=listener.accept();deadline=time.monotonic()+8
while not target.exists():
 if time.monotonic()>deadline:raise RuntimeError('Fresh relay target unavailable')
 time.sleep(.05)
a=json.loads(target.read_text());host=socket.create_connection((a['host'],a['port']),timeout=8);client.settimeout(None);host.settimeout(None);print('Fresh Wave endpoint TCP connected',flush=True);total=0;deadline=time.monotonic()+70
try:
 while time.monotonic()<deadline:
  ready,_,_=select.select([client,host],[],[],1)
  for source in ready:
   data=source.recv(65536)
   if not data:raise EOFError()
   (host if source is client else client).sendall(data);total+=len(data)
except EOFError:pass
finally:
 client.close();host.close();listener.close();print(json.dumps({'closed':True,'bytesRelayed':total}),flush=True)
