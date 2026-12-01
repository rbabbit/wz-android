from checks import *
import sys
mode=sys.argv[1];maze=mode=='maze';item='GuardTower1'
qa.wait('!!window.QuickTowers?.report()?.snapshot',240)
if maze and qa.evaluate('QuickTowers.report().snapshot.phase==="escort-briefing"'):
 qa.tap('#escort-briefing button',True);qa.wait('QuickTowers.report().snapshot.phase!=="escort-briefing"')
qa.wait('!!window.__kalaWarzoneTouch?.report()?.hudVisible',60)
if maze:
 qa.evaluate('QuickTowers.takeCamera()')
 qa.wait('QuickTowers.report().snapshot.escort.following===false',20)
 qa.capture('maze-free-camera-ready')
qa.evaluate('QuickTowers.commandWheelAction('+json.dumps('build' if maze else 't1')+')')
qa.evaluate('parent.document.querySelector("#quick-towers-structures").scrollTop=0')
qa.tap('#quick-towers-structures .defence-row:nth-child(2) .defence-build',True)
def snapshot():return qa.evaluate('QuickTowers.report().snapshot')
def count(s):return s['escort']['builds'].get(item,0) if maze else 2-s['buildsLeft'][item]
def tap_point(p):
 before=snapshot();qa.canvas_tap(p['screen']['x'],p['screen']['y'])
 qa.wait('QuickTowers.report().snapshot.nonce!=='+json.dumps(before['nonce']),20)
 result=snapshot()
 path='/data/mp/multiplay/script/rules/'+('world-build-command.json' if maze else 'quick-towers-command.json')
 result['_qaCommand']=qa.evaluate('JSON.parse((window.LaunchedModule||window.Module).FS.readFile('+json.dumps(path)+',{encoding:"utf8"}))')
 return result
points=qa.evaluate("""(()=>{const t=WarzoneTerrain,r=parent.document.querySelector('#quick-towers-picker').getBoundingClientRect(),v=t.view(),out=[];for(let y=v.height*.5;y<v.height*.85;y+=35)for(let x=Math.max(r.right+40,v.width*.55);x<v.width*.84;x+=40){const p=t.pick(x,y);if(p)out.push({screen:{x,y},tile:{x:p.x,y:p.y},height:p.height})}const floor=Math.min(...out.map(p=>p.height));return out.filter(p=>p.height<=floor+3)})()""")
check(mode+' observed native ground available',bool(points),points[:3])
before=snapshot();initial=count(before)
for p in points[:6]:
 after=tap_point(p)
 if count(after)==initial+1:break
else:raise RuntimeError('No native placement on observed ground: '+str(after))
check(mode+' physical placement creates first native defence',count(after)==initial+1,{'point':p,'snapshot':after})
actual=after['_qaCommand'];check(mode+' first native coordinates match observed tile',actual['x']==p['tile']['x'] and actual['y']==p['tile']['y'],{'requested':p,'actual':actual})
def projected(dx,dy):
 x=p['tile']['x']+dx;y=p['tile']['y']+dy
 return qa.evaluate("""(()=>{const t=WarzoneTerrain,x=X,y=Y,wx=x*128+64,wy=y*128+64,z=t.heightAt(wx,wy),v=t.view(),b=parent.document.querySelector('#quick-towers-picker').getBoundingClientRect(),s=z===null?null:t.project(wx,wy,z);if(!s||s.x<=b.right+15||s.x>=v.width-170||s.y<75||s.y>v.height-45)return null;const pick=t.pick(s.x,s.y);return pick&&pick.x===x&&pick.y===y?{screen:s,tile:{x,y}}:null})()""".replace('X',str(x)).replace('Y',str(y)))
near=[]
for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
 target=projected(dx,dy)
 if not target:continue
 result=tap_point(target);actual=result['_qaCommand'];near.append({'point':target,'actual':actual,'count':count(result),'message':result['message']})
 check(mode+' adjacent native coordinates match tile '+str(len(near)),actual['x']==target['tile']['x'] and actual['y']==target['tile']['y'],near[-1])
 check(mode+' adjacent physical placement retains stock '+str(len(near)),count(result)==initial+1,near[-1])
 if ('enough room' if maze else 'open, buildable ground') in result['message']:break
check(mode+' native model clearance rejects adjacent site',bool(near) and any(('enough room' if maze else 'open, buildable ground')in r['message'] for r in near),near)
far=[]
for dx,dy in [(2,0),(0,2),(-2,0),(0,-2),(3,0),(0,3),(-3,0),(0,-3)]:
 target=projected(dx,dy)
 if not target:continue
 result=tap_point(target);actual=result['_qaCommand'];far.append({'point':target,'actual':actual,'count':count(result),'message':result['message']})
 check(mode+' separated native coordinates match tile '+str(len(far)),actual['x']==target['tile']['x'] and actual['y']==target['tile']['y'],far[-1])
 if count(result)==initial+2:break
check(mode+' separated physical placement consumes next stock',bool(far) and far[-1]['count']==initial+2,far)
save(mode+'-spacing-final','QuickTowers.report()');qa.capture(mode+'-spaced-defences')
(Q/(mode+'-spacing.json')).write_text(json.dumps({'near':near,'far':far,'initial':before,'final':result,'first':p},indent=2))
qa.adb('shell','input','keyevent','4')
print(mode.upper()+' MODEL SPACING PASSED',flush=True)
