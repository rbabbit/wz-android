import qa,json,time
qa.wait('!!document.getElementById("canvas")&&document!==parent.document',50)
value=qa.evaluate('''(()=>{if(window.Module?.ctx||window.LaunchedModule?.ctx)throw Error('Control installed too late');const original=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(type,attributes,...rest){if(this.id==='canvas'&&/^webgl/.test(type))attributes={...attributes,preserveDrawingBuffer:true};return original.call(this,type,attributes,...rest)};window.__qaPreserveBuffer=true;return {probe:'preserveDrawingBuffer',url:location.href}})()''')
assert value,value
print(value,flush=True)
qa.wait('!!QuickTowers.report().snapshot',140)
qa.wait('__kalaWarzoneTouch.report().hudVisible',60)
value=qa.evaluate('({control:!!window.__qaPreserveBuffer,attributes:Module.canvas.getContext("webgl2").getContextAttributes()})')
assert value['attributes']['preserveDrawingBuffer'],value
(qa.Q/'quick-buffer-control.json').write_text(json.dumps(value,indent=2))
qa.capture('quick-buffer-control')
print('Preserved-buffer diagnostic ready',flush=True)
