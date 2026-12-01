from checks import *
import sys
name=sys.argv[1]
if name.startswith('mp'):
 qa.wait('parent.PcMultiplayerSession.phase==="game"&&parent.document.querySelector("#loading-cover").hidden',60)
 qa.wait('PcMultiplayerNative.state.canIssueOrders&&PcMultiplayerNative.state.worldReady',30)
 presented_capture('mp-final-presentation-ready');battlefield_check('mp-final-presentation-ready')
 save('mp-before-build-control-state','({touch:__kalaWarzoneTouch.report(),native:PcMultiplayerNative.state,intent:PcMultiplayerNative.combatLockIntent,phase:parent.PcMultiplayerSession.phase,hidden:document.hidden})')
qa.wait('parent.innerWidth>1200');qa.evaluate('__warzoneCommands.open("build")');qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().selectingTrucks')
qa.tap('#wt-build-sidebar [data-category=DEFENCES]',True)
qa.tap('#wt-sidebar-catalogue [data-build=PillBox1]',True);qa.wait('__warzoneCommands.report().placement==="PillBox1"')
state=qa.evaluate('__warzoneCommands.report()')
if not state['nativeBuildGroup']:
 (Q/(name+'-initial-selection.json')).write_text(json.dumps(state,indent=2))
 qa.evaluate('void __warzoneCommands.openBuild()')
 try:qa.wait('__warzoneCommands.report().nativeBuildGroup.length>0',20)
 except RuntimeError:
  if name.startswith('mp'):save('mp-selection-timeout','({touch:__kalaWarzoneTouch.report(),native:PcMultiplayerNative.state,intent:PcMultiplayerNative.combatLockIntent,phase:parent.PcMultiplayerSession.phase,hidden:document.hidden,commands:__warzoneCommands.report()})')
  raise
 state=qa.evaluate('__warzoneCommands.report()')
workers=state['nativeBuildGroup'];check(name+' existing selected truck fixture',bool(workers),state['snapshot']['trucks'])
truck=next(t for t in state['snapshot']['trucks']if t['id']in workers)
points=qa.evaluate("(()=>{const t=WarzoneTerrain,r=parent.document.querySelector('#wt-build-sidebar').getBoundingClientRect(),out=[];for(const dx of [3,-3,5,-5])for(const dy of [-2,-4,2,4]){const x=TX+dx,y=TY+dy,wx=x*128+64,wy=y*128+64,z=t.heightAt(wx,wy),p=z===null?null:t.project(wx,wy,z),v=t.view();if(p&&p.x>r.right+25&&p.x<v.width-160&&p.y>90&&p.y<v.height-50)out.push({x,y,screen:p})}return out})()".replace('TX',str(truck['x'])).replace('TY',str(truck['y'])))
check(name+' observed projected sites outside controls',bool(points),points)
for p in points[:8]:
 result=qa.h['command']('preview-build',{'itemId':'PillBox1','x':p['x'],'y':p['y'],'workerIds':workers,'session':state['session']})
 if result['ok']:break
else:raise RuntimeError('Native fixture has no reachable sampled site')
(Q/(name+'-fixture.json')).write_text(json.dumps({'site':p,'workers':workers,'session':state['session']},indent=2))
before=state['snapshot']['jobs'];qa.canvas_tap(p['screen']['x'],p['screen']['y'])
qa.wait('__warzoneCommands.report().snapshot.jobs.some(j=>j.itemId==="PillBox1"&&j.x==='+str(p['x'])+'&&j.y==='+str(p['y'])+')',25)
placed=save('delivery-'+name+'-placed','__warzoneCommands.report()');job=next(j for j in placed['snapshot']['jobs']if j['itemId']=='PillBox1'and j['x']==p['x']and j['y']==p['y'])
check(name+' physical placement reaches native queue',bool(job['workers']),{'site':p,'job':job,'trucks':placed['snapshot']['trucks']});qa.capture('delivery-'+name+'-construction')
near=[]
for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
 reply=qa.h['command']('preview-build',{'itemId':'PillBox1','x':p['x']+dx,'y':p['y']+dy,'workerIds':workers,'session':state['session']})
 near.append({'dx':dx,'dy':dy,'reply':reply})
check(name+' queued enlarged neighbours rejected',all(not v['reply']['ok'] for v in near) and any(v['reply']['reason']=='site-too-close' for v in near),near)
model=save(name+'-native-model-rects','JSON.parse(Module.FS.readFile("/data/mp/multiplay/script/rules/structure-model-clearance-154.json",{encoding:"utf8"}))')
check(name+' native PIE geometry published and walls exempt',model['PillBox1']['scaled'] and model['A0HardcreteMk1Wall']['exempt'] and not model['A0LightFactory']['scaled'],model['PillBox1'])

qa.wait('__warzoneCommands.report().snapshot.jobs.some(j=>j.id==='+json.dumps(job['id'])+'&&j.status==="done")||__warzoneCommands.report().snapshot.finishedBuilds.some(j=>j.id==='+json.dumps(job['id'])+')',75)
finished=save('delivery-'+name+'-completed','__warzoneCommands.report().snapshot');check(name+' normal native construction completes',any(j['id']==job['id']for j in finished['finishedBuilds'])or any(j['id']==job['id']and j['status']=='done'for j in finished['jobs']),finished)

near=[]
for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
 reply=qa.h['command']('preview-build',{'itemId':'PillBox1','x':p['x']+dx,'y':p['y']+dy,'workerIds':workers,'session':state['session']})
 near.append({'dx':dx,'dy':dy,'reply':reply})
check(name+' completed enlarged neighbours rejected',all(not v['reply']['ok'] for v in near),near)
far=[]
for dx,dy in [(2,0),(0,2),(-2,0),(0,-2),(3,0)]:
 reply=qa.h['command']('preview-build',{'itemId':'PillBox1','x':p['x']+dx,'y':p['y']+dy,'workerIds':workers,'session':state['session']})
 far.append({'dx':dx,'dy':dy,'reply':reply})
 if reply['ok']:break
check(name+' separated model footprint accepted',any(v['reply']['ok'] for v in far),far)
(Q/(name+'-spacing.json')).write_text(json.dumps({'near':near,'far':far,'model':model['PillBox1']},indent=2))
if name.startswith('towers'):
 dx,dy=far[-1]['dx'],far[-1]['dy'];x,y=p['x']+dx,p['y']+dy
 qa.evaluate('void __warzoneCommands.selectMode()');qa.wait('!__warzoneCommands.report().buildOpen')
 qa.evaluate('__warzoneCommands.open("build")');qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().selectingTrucks&&!__warzoneCommands.report().sidebarOpening')
 qa.tap('#wt-build-sidebar [data-category=DEFENCES]',True);qa.tap('#wt-sidebar-catalogue [data-build=PillBox1]',True)
 target=qa.evaluate('(()=>{const t=WarzoneTerrain,x='+str(x)+',y='+str(y)+',z=t.heightAt(x*128+64,y*128+64);return t.project(x*128+64,y*128+64,z)})()')
 qa.canvas_tap(target['x'],target['y'])
 qa.wait('__warzoneCommands.report().snapshot.jobs.some(j=>j.itemId==="PillBox1"&&j.x==='+str(x)+'&&j.y==='+str(y)+')',25)
 second=qa.evaluate('__warzoneCommands.report().snapshot.jobs.find(j=>j.itemId==="PillBox1"&&j.x==='+str(x)+'&&j.y==='+str(y)+')')
 qa.wait('__warzoneCommands.report().snapshot.finishedBuilds.some(j=>j.id==='+json.dumps(second['id'])+')||__warzoneCommands.report().snapshot.jobs.some(j=>j.id==='+json.dumps(second['id'])+'&&j.status==="done")',90)
 check(name+' separated second structure completes',True,second)
 save(name+'-two-native-builds','__warzoneCommands.report().snapshot')
qa.evaluate('void __warzoneCommands.selectMode()')
qa.wait('!__warzoneCommands.report().buildOpen');qa.capture('delivery-'+name+'-built-battlefield')
print(name+' NATIVE BUILD COMPLETE',flush=True)
