import qa,base64
qa.evaluate('(()=>{window.__qaNativeCanvasImage=null;requestAnimationFrame(()=>{window.__qaNativeCanvasImage=Module.canvas.toDataURL("image/png")});return true})()')
data=qa.wait('window.__qaNativeCanvasImage',15)
(qa.Q/'r13-native-canvas.png').write_bytes(base64.b64decode(data.split(',')[1]))
print('Native canvas captured')
