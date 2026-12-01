import qa,routes,json,time
if not qa.h['route']('mp-state').get('landingGeneration'):
 try:routes.home();routes.tap('Multiplayer')
 except KeyError:pass
end=time.monotonic()+45;generation=''
while time.monotonic()<end:
 view=qa.h['route']('mp-state');generation=view.get('landingGeneration','')
 if generation:break
 time.sleep(.2)
assert generation,'Native MP landing did not become ready'
print('Native MP activity ready',flush=True)
qa.h['ev']("window.start(['--join=10.0.2.2:22252','--window','--resolution='+innerWidth+'x'+innerHeight,'--noshadows'])",True)
qa.wait('!!document.getElementById("canvas")&&document!==parent.document',30)
print(qa.evaluate("""(()=>{if(window.LaunchedModule?.ctx)throw Error('Probe installed too late');const original=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(type,attributes,...rest){if(this.id==='canvas'&&/^webgl/.test(type))attributes={...attributes,preserveDrawingBuffer:true};return original.call(this,type,attributes,...rest)};return {probe:'preserveDrawingBuffer',url:location.href}})()"""),flush=True)
end=time.monotonic()+45
while time.monotonic()<end:
 if qa.h['route']('mp-state').get('sessionActive'):break
 time.sleep(.2)
else:raise RuntimeError('Private session did not become active')
qa.h['ev']('AndroidMultiplayer.landingSessionStarted('+json.dumps(generation)+')',True)
end=time.monotonic()+120
while time.monotonic()<end:
 if qa.h['ev']('window.PcMultiplayerSession?.phase',True)=='room':break
 time.sleep(.3)
else:raise RuntimeError('Private native room did not open')
qa.wait('!!parent.document.getElementById("mp-room-ready")&&!parent.document.getElementById("mp-room-ready").disabled',45)
qa.tap('#mp-room-ready',True)
qa.wait('!!window.__warzoneCommands?.report()?.snapshot',120)
print('Private native MP world available',flush=True)
