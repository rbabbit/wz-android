"""Client for existing external, same-signer helper095; never shipped in the app.
Use real controls to change game state. This client reads actual reports/geometry.
No seeded units, wallet changes or imported saves are used by this task.
"""
import socket,json,time
def request(command,**fields):
    with socket.create_connection(('127.0.0.1',27888),timeout=15) as s:
        s.sendall((json.dumps({'command':command,**fields})+'\n').encode())
        raw=s.makefile('rb').readline()
    r=json.loads(raw);assert r.get('ok'),r;return r
def evaluate(js,activity='main'):
    return json.loads(request('eval',javascript=js,activity=activity)['value'])
def wait(js,seconds=90):
    end=time.monotonic()+seconds;last=None
    while time.monotonic()<end:
        try:last=evaluate(js)
        except AssertionError as error:
            # WASM compilation can occupy the renderer beyond the external
            # helper's 12-second callback limit. Keep the overall deadline.
            if 'TimeoutException' not in str(error):raise
            continue
        if last:return last
        time.sleep(.35)
    raise RuntimeError('Native report not ready: '+str(last))
if __name__=='__main__':print(request('ping'))
