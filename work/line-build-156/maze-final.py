import qa,json,time,struct
from ffa_check import check,save
qa.wait('!!window.QuickTowers?.report()?.snapshot',150);qa.wait('__kalaWarzoneTouch.report().hudVisible',45)
end=time.monotonic()+30
while qa.h['route']('state')['loadingOverlay'] is not None:
 if time.monotonic()>end:raise RuntimeError('Maze native loading cover remains')
 time.sleep(.2)

def report():return qa.evaluate('QuickTowers.report()')
if report()['snapshot']['phase']=='escort-briefing':qa.tap('#escort-briefing button',True);qa.wait('QuickTowers.report().snapshot.phase!=="escort-briefing"')
initial=report()['snapshot'];baseline={str(v['id']):v['tile']for v in initial['escort']['convoy']}
if initial['escort']['following']:qa.evaluate('QuickTowers.commandWheelAction("follow")');qa.wait('!QuickTowers.report().snapshot.escort.following',20)
qa.evaluate('QuickTowers.commandWheelAction("build")');qa.wait('!parent.document.querySelector("#quick-towers-picker").hidden')
card='#quick-towers-structures .defence-row';item=qa.evaluate('JSON.parse(parent.document.querySelector('+json.dumps(card+' [data-wz-unit-preview]')+').dataset.wzUnitPreview).structure')
qa.tap(card+' .defence-build',True);qa.wait('QuickTowers.report().placementArmed&&parent.document.querySelector("#quick-towers-picker").hidden');check('maze final physical selection hides picker',True);qa.capture('maze-final-picker-hidden')
s=report()['snapshot'];tx,ty=s['escort']['tile'];points=qa.evaluate('(()=>{const t=WarzoneTerrain,v=t.view(),a=[];for(const dx of [3,-3,5,-5])for(const dy of [-4,2,-6,4]){const x='+str(tx)+'+dx,y='+str(ty)+'+dy,z=t.heightAt(x*128+64,y*128+64),p=z===null?null:t.project(x*128+64,y*128+64,z);if(!p||p.x<50||p.x>v.width-150||p.y<90||p.y>v.height-70)continue;const pick=t.pick(p.x,p.y),f=parent.document.querySelector("#warzone-game-frame").getBoundingClientRect(),hit=parent.document.elementFromPoint(p.x+f.x,p.y+f.y);if(pick&&pick.x===x&&pick.y===y&&hit?.id==="warzone-game-frame")a.push({x,y,screen:p});}return a})()')
check('maze final fixture uses live native positions and reachable visible ground',bool(points),{'convoy':s['escort']['convoy'],'points':points[:4]})
base=s['escort']['builds'].get(item,0);attempts=[]
for p in points[:6]:
 before=report()['snapshot'];qa.canvas_tap(p['screen']['x'],p['screen']['y'])
 try:qa.wait('QuickTowers.report().snapshot.nonce!=='+json.dumps(before['nonce']),12)
 except RuntimeError:
  attempts.append({'point':p,'acknowledged':False});continue
 r=report();attempts.append({'point':p,'message':r['snapshot']['message'],'acknowledged':True})
 if r['snapshot']['escort']['builds'].get(item,0)==base+1:break
else:save('maze-final-fixture-attempts',attempts);qa.capture('maze-final-fixture-failed');raise RuntimeError('Maze samples did not produce an accepted native site')
save('maze-final-fixture-attempts',attempts);check('maze final native placement consumes one real quota and returns picker',not r['placementArmed'] and r['snapshot']['escort']['builds'].get(item,0)==base+1 and qa.evaluate('!parent.document.querySelector("#quick-towers-picker").hidden'),r['snapshot']['placement']);save('maze-final-placed',r);qa.capture('maze-final-picker-returned')
qa.tap(card+' .defence-build',True);qa.wait('QuickTowers.report().placementArmed');nonce=report()['snapshot']['nonce']
# Resolve the same built tile again after the UI return; do not reuse a moving camera's screen coordinates.
target=qa.evaluate('(()=>{const t=WarzoneTerrain,x='+str(p['x'])+',y='+str(p['y'])+',z=t.heightAt(x*128+64,y*128+64),p=t.project(x*128+64,y*128+64,z);return {...p,tile:t.pick(p.x,p.y)}})()');assert target['tile']['x']==p['x'] and target['tile']['y']==p['y']
qa.canvas_tap(target['x'],target['y']);qa.wait('QuickTowers.report().snapshot.nonce!=='+json.dumps(nonce),20);r=report()
check('maze final invalid site retains armed selection and real stock',r['placementArmed'] and r['snapshot']['escort']['builds'].get(item,0)==base+1,r['snapshot']['message']);qa.capture('maze-final-invalid-selection-retained')
qa.adb('shell','input','keyevent','4');qa.wait('!QuickTowers.report().placementArmed');check('maze final Back cancels armed placement',qa.evaluate('parent.document.querySelector("#quick-towers-picker").hidden'))
qa.tap('#cw-shortcuts [data-cw=wheel]',True);qa.wait('parent.document.documentElement.dataset.cwOpen==="true"');qa.tap('#cw-sectors [data-cw=build]',True);qa.wait('!parent.document.querySelector("#quick-towers-picker").hidden');check('maze final physical Build reopening works',True)
g=qa.evaluate('(()=>{const e=parent.document.querySelector("#quick-towers-structures");return {r:e.getBoundingClientRect().toJSON(),top:e.scrollTop,range:e.scrollHeight-e.clientHeight,w:parent.innerWidth,h:parent.innerHeight}})()')
save('maze-final-picker-layout',g)
if g['range']>20:
 png=qa.adb('exec-out','screencap','-p');w,h=struct.unpack('>II',png[16:24]);b=g['r'];x=(b['x']+b['width']*.3)*w/g['w'];a=(b['bottom']-20)*h/g['h'];z=(b['y']+20)*h/g['h'];qa.adb('shell','input','swipe',str(round(x)),str(round(a)),str(round(x)),str(round(z)),'650');qa.wait('parent.document.querySelector("#quick-towers-structures").scrollTop>'+str(g['top']+5),15)
 check('maze final finger scroll does not arm a card or hide picker',not report()['placementArmed'] and qa.evaluate('!parent.document.querySelector("#quick-towers-picker").hidden'));qa.capture('maze-final-scrolled')
qa.adb('shell','input','keyevent','4');qa.wait('parent.document.querySelector("#quick-towers-picker").hidden')
if qa.evaluate('QuickTowers.commandWheelControls().start.enabled'):
 qa.tap('#cw-shortcuts [data-cw=wheel]',True);qa.wait('parent.document.documentElement.dataset.cwOpen==="true"');qa.tap('#cw-sectors [data-cw=start]',True)
qa.wait('QuickTowers.report().snapshot.escort.convoy.some(v=>JSON.stringify(v.tile)!==JSON.stringify('+json.dumps(baseline)+'[String(v.id)]))',45)
now=save('maze-final-convoy-moved',report()['snapshot']);check('maze final real convoy movement continues after menu and Back',initial['session']==now['session'] and any(v['tile']!=baseline.get(str(v['id']))for v in now['escort']['convoy']),{'before':initial['escort']['convoy'],'after':now['escort']['convoy']});qa.capture('maze-final-convoy-moved')
print('PASS exact156 final Maze journey',flush=True)
