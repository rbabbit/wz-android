"""Temporary localhost-only QA relay; not shipped in the app."""
import socket,select,json,time
listener=socket.socket();listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);listener.bind(('127.0.0.1',22122));listener.listen(1);listener.settimeout(90)
print('Temporary IPv6 test upstream ready',flush=True)
client,_=listener.accept();host=socket.create_connection(('78.56.24.67',2102),timeout=8);client.settimeout(None);host.settimeout(None);print('Wave host TCP connected',flush=True);total=0;deadline=time.monotonic()+90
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
