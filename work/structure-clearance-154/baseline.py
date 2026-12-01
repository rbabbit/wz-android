from checks import *
import sys
name=sys.argv[1]
qa.wait('!!__warzoneCommands?.report()?.snapshot',60);qa.wait('parent.innerWidth>1200');qa.evaluate('__warzoneCommands.open("build")');qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().selectingTrucks')
qa.tap('#wt-build-sidebar [data-category=DEFENCES]',True)
qa.tap('#wt-sidebar-catalogue [data-build=GuardTower1]',True);qa.wait('__warzoneCommands.report().placement==="GuardTower1"')
state=qa.evaluate('__warzoneCommands.report()');workers=state['nativeBuildGroup'];check(name+' existing selected truck fixture',bool(workers),state['snapshot']['trucks'])
truck=next(t for t in state['snapshot']['trucks']if t['id']in workers)
points=qa.evaluate("(()=>{const t=WarzoneTerrain,r=parent.document.querySelector('#wt-build-sidebar').getBoundingClientRect(),out=[];for(const dx of [3,-3,5,-5])for(const dy of [-2,-4,2,4]){const x=TX+dx,y=TY+dy,wx=x*128+64,wy=y*128+64,z=t.heightAt(wx,wy),p=z===null?null:t.project(wx,wy,z),v=t.view();if(p&&p.x>r.right+25&&p.x<v.width-160&&p.y>90&&p.y<v.height-50)out.push({x,y,screen:p})}return out})()".replace('TX',str(truck['x'])).replace('TY',str(truck['y'])))
check(name+' observed projected sites outside controls',bool(points),points)
for p in points[:8]:
 result=qa.h['command']('preview-build',{'itemId':'GuardTower1','x':p['x'],'y':p['y'],'workerIds':workers,'session':state['session']})
 if result['ok']:break
else:raise RuntimeError('Native fixture has no reachable sampled site')
before=state['snapshot']['jobs'];qa.canvas_tap(p['screen']['x'],p['screen']['y'])
qa.wait('__warzoneCommands.report().snapshot.jobs.some(j=>j.itemId==="GuardTower1"&&j.x==='+str(p['x'])+'&&j.y==='+str(p['y'])+')',25)
placed=save('delivery-'+name+'-placed','__warzoneCommands.report()');job=next(j for j in placed['snapshot']['jobs']if j['itemId']=='GuardTower1'and j['x']==p['x']and j['y']==p['y'])
check(name+' physical placement reaches native queue',bool(job['workers']),{'site':p,'job':job,'trucks':placed['snapshot']['trucks']});qa.capture('delivery-'+name+'-construction')
qa.wait('__warzoneCommands.report().snapshot.jobs.some(j=>j.id==='+json.dumps(job['id'])+'&&j.status==="done")||__warzoneCommands.report().snapshot.finishedBuilds.some(j=>j.id==='+json.dumps(job['id'])+')',75)
finished=save('delivery-'+name+'-completed','__warzoneCommands.report().snapshot');check(name+' normal native construction completes',any(j['id']==job['id']for j in finished['finishedBuilds'])or any(j['id']==job['id']and j['status']=='done'for j in finished['jobs']),finished)
qa.evaluate('void __warzoneCommands.selectMode()')
qa.wait('!__warzoneCommands.report().buildOpen');qa.capture('delivery-'+name+'-built-battlefield')

repro=[]
for dx,dy in [(1,0),(-1,0),(0,1),(0,-1),(2,0)]:
 result=qa.h['command']('preview-build',{'itemId':'GuardTower1','x':p['x']+dx,'y':p['y']+dy,'workerIds':workers,'session':state['session']})
 repro.append({'dx':dx,'dy':dy,'result':result})
(Q/'baseline-adjacent.json').write_text(json.dumps({'site':p,'checks':repro},indent=2))
check('baseline allows adjacent enlarged structures',any(v['result']['ok'] for v in repro if abs(v['dx'])+abs(v['dy'])==1),repro)
qa.capture('baseline-overlap-site')
print('Baseline reproduced native adjacent acceptance for enlarged defences',flush=True)

