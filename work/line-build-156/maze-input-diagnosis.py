import qa,json
qa.wait('QuickTowers.report().snapshot.nonce==="10"',15)
before=qa.evaluate('({nonce:QuickTowers.report().snapshot.nonce,taps:__kalaWarzoneTouch.report().taps,point:WarzoneTerrain.pick(720,400)})')
qa.canvas_tap(720,400)
after=qa.evaluate('({nonce:QuickTowers.report().snapshot.nonce,taps:__kalaWarzoneTouch.report().taps,mail:Module.FS.readFile("/data/mp/multiplay/script/rules/world-build-command.json",{encoding:"utf8"}),report:QuickTowers.report()})')
(qa.Q/'maze-physical-diagnosis.json').write_text(json.dumps({'before':before,'after':after},indent=2));print(json.dumps({'before':before,'after':after}))
