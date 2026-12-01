import qa,json
source=(qa.Q/'picker-drag.js').read_text()
assert qa.evaluate('('+source+')(parent.document.querySelector("#quick-towers-structures"))')is True
qa.adb('shell','input','swipe','450','650','450','250','700')
qa.wait('parent.document.querySelector("#quick-towers-structures").scrollTop>5',12)
value=qa.evaluate('({scroll:parent.document.querySelector("#quick-towers-structures").scrollTop,stock:QuickTowers.report().snapshot.escort.builds})')
(qa.Q/'MAZE-DRAG-DIAGNOSIS.json').write_text(json.dumps({'prototypeOnly':True,'result':value},indent=2));print(value)
