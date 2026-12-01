from checks import *
qa.evaluate('QuickTowers.commandWheelAction("t1")')
qa.adb('shell','input','keyevent','4');qa.wait('!QuickTowers.report().buildMenuOpen')
qa.tap('#cw-shortcuts [data-cw=wheel]',True);qa.wait('parent.document.documentElement.dataset.cwOpen==="true"')
qa.tap('#cw-sectors [data-cw=t1]',True);qa.wait('QuickTowers.report().buildMenuOpen')
check('Quick Android Back and physical tier reopening',True)
qa.evaluate('parent.document.querySelector("#quick-towers-structures").scrollTop=0')
qa.tap('#quick-towers-structures .defence-row:nth-child(2) .defence-build',True)
before=qa.evaluate('QuickTowers.report()');item=before['selectedStructure'];stock=before['snapshot']['buildsLeft'][item]
points=qa.evaluate("(()=>{const t=WarzoneTerrain,r=parent.document.querySelector('#quick-towers-picker').getBoundingClientRect(),v=t.view(),out=[];for(let y=v.height*.5;y<v.height*.85;y+=35)for(let x=Math.max(r.right+40,v.width*.55);x<v.width*.84;x+=40){const p=t.pick(x,y);if(p)out.push({screen:{x,y},tile:{x:p.x,y:p.y},height:p.height})}const floor=Math.min(...out.map(p=>p.height));return out.filter(p=>p.height<=floor+3)})()")
check('Quick observed native ground fixture available',bool(points),points[:3])
for p in points[:4]:
 nonce=qa.evaluate('QuickTowers.report().snapshot.nonce')
 qa.canvas_tap(p['screen']['x'],p['screen']['y'])
 qa.wait('QuickTowers.report().snapshot.nonce!=='+json.dumps(nonce),15)
 after=qa.evaluate('QuickTowers.report().snapshot')
 if after['buildsLeft'][item]<stock:break
else:raise RuntimeError('Quick native placement rejected observed samples: '+str(after))
check('Quick physical selection and ground tap consumes one native defence',after['buildsLeft'][item]==stock-1,{'item':item,'before':stock,'after':after['buildsLeft'][item],'point':p,'message':after['message']})
save('final-quick-placed','QuickTowers.report()');qa.capture('final-quick-placed')
print('QUICK NATIVE PLACEMENT PASSED',flush=True)
