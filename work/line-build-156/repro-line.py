import qa,json,time,struct
s=qa.evaluate('__warzoneCommands.report()');w=s['nativeBuildGroup'];pts=json.loads((qa.Q/'baseline-projected.json').read_text())
a=next(p for p in pts if p['x']==17 and p['y']==18);b=next(p for p in pts if p['x']==21 and p['y']==18)
reply=qa.h['command']('preview-build',{'itemId':'PillBox5','x':a['x'],'y':a['y'],'workerIds':w,'session':s['session']});assert reply['ok'],reply
f=qa.evaluate('({r:parent.document.getElementById("warzone-game-frame").getBoundingClientRect().toJSON(),w:parent.innerWidth,h:parent.innerHeight})');png=qa.adb('exec-out','screencap','-p');width,height=struct.unpack('>II',png[16:24])
def xy(p):return [round((p['p']['x']+f['r']['x'])*width/f['w']),round((p['p']['y']+f['r']['y'])*height/f['h'])]
qa.adb('shell','input','swipe',*map(str,xy(a)+xy(b)),'1100')
qa.wait('!!__warzoneCommands.report().lastLine',30)
end=time.monotonic()+65
while time.monotonic()<end:
 r=qa.evaluate('__warzoneCommands.report()');jobs=r['snapshot']['jobs']
 if any(j['status']=='blocked'for j in jobs) or r['snapshot']['finishedBuilds']:
  (qa.Q/'baseline-line-observed.json').write_text(json.dumps(r,indent=2));print(json.dumps({'line':r['lastLine'],'jobs':jobs,'trucks':r['snapshot']['trucks'],'finished':r['snapshot']['finishedBuilds']}));break
 time.sleep(.4)
else:
 (qa.Q/'baseline-line-observed.json').write_text(json.dumps(r,indent=2));print(json.dumps({'line':r['lastLine'],'jobs':jobs,'trucks':r['snapshot']['trucks']}))
qa.capture('baseline-line-observed')
