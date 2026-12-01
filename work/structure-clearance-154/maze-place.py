from checks import *
qa.wait('parent.innerWidth>1200');qa.evaluate('QuickTowers.commandWheelAction("build")')
qa.adb('shell','input','keyevent','4');qa.wait('parent.document.querySelector("#quick-towers-picker").hidden')
qa.tap('#cw-shortcuts [data-cw=wheel]',True);qa.wait('parent.document.documentElement.dataset.cwOpen==="true"')
qa.tap('#cw-sectors [data-cw=build]',True);qa.wait('!parent.document.querySelector("#quick-towers-picker").hidden')
check('Maze Android Back and physical Build reopening',True)
qa.evaluate('parent.document.querySelector("#quick-towers-structures").scrollTop=0')
qa.tap('#quick-towers-structures .defence-row:nth-child(2) .defence-build',True)
before=qa.evaluate('QuickTowers.report().snapshot')
# Choose actual observed ground on screen, outside the panel; native placement validates it.
points=qa.evaluate("(()=>{const t=WarzoneTerrain,body=parent.document.querySelector('#quick-towers-picker').getBoundingClientRect(),view=t.view(),out=[];for(let y=view.height*.55;y<view.height*.9;y+=40)for(let x=Math.max(body.right+40,view.width*.55);x<view.width*.83;x+=45){const p=t.pick(x,y);if(p)out.push({screen:{x,y},tile:{x:p.x,y:p.y},height:p.height})}const floor=Math.min(...out.map(p=>p.height));return out.filter(p=>p.height<=floor+3).sort((a,b)=>b.tile.x-a.tile.x)})()")
check('Maze actual visible ground fixture available',bool(points),points[:4])
for p in points[:4]:
 qa.canvas_tap(p['screen']['x'],p['screen']['y'])
 qa.wait('QuickTowers.report().snapshot.nonce!=='+json.dumps(before['nonce']),15)
 after=qa.evaluate('QuickTowers.report().snapshot')
 if after['escort']['builds'].get('GuardTower1',0)>before['escort']['builds'].get('GuardTower1',0):break
 before=after
else:raise RuntimeError('Native Maze placement rejected sampled ground: '+str(after))
check('Maze physical card and terrain tap creates native defence',after['escort']['builds'].get('GuardTower1',0)>0,{'point':p,'snapshot':after})
qa.capture('delivery-maze-built');save('delivery-maze-built','QuickTowers.report().snapshot')
initial=json.loads((Q/'delivery-maze-wide.json').read_text())['state']
if after['phase']=='escort-ready' and qa.evaluate('QuickTowers.commandWheelControls().start.enabled'):
 qa.evaluate('QuickTowers.closeCommandWheelBuild()')
 qa.tap('#cw-shortcuts [data-cw=wheel]',True)
 qa.wait('parent.document.documentElement.dataset.cwOpen==="true"')
 qa.tap('#cw-sectors [data-cw=start]',True)
baseline={str(v['id']):v['tile'] for v in initial['escort']['convoy']}
qa.wait('QuickTowers.report().snapshot.escort.convoy.some(v=>JSON.stringify(v.tile)!==JSON.stringify('+json.dumps(baseline)+'[String(v.id)]))',40)
current=save('delivery-maze-moved','QuickTowers.report().snapshot')
check('Maze original convoy IDs physically move after Build returns',initial['session']==current['session'] and any(v['tile']!=baseline.get(str(v['id'])) for v in current['escort']['convoy']),{'before':initial['escort']['convoy'],'after':current['escort']['convoy'],'phase':current['phase']})
qa.capture('delivery-maze-moved')
