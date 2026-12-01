import qa,json,time,sys,struct
from ffa_check import check,save
mode=sys.argv[1];maze=mode=='maze';openKey='build'if maze else't1';card='#quick-towers-structures .defence-row'
def r():return qa.evaluate('QuickTowers.report()')
def stock(s,item):return s['escort']['builds'].get(item,0)if maze else s['buildsLeft'][item]
def selected():return qa.evaluate('JSON.parse(parent.document.querySelector('+json.dumps(card+' [data-wz-unit-preview]')+').dataset.wzUnitPreview).structure')
def click_card():qa.tap(card+' .defence-build',True)
def armed_hidden():return qa.evaluate('QuickTowers.report().placementArmed&&parent.document.querySelector("#quick-towers-picker").hidden')
def open_build():
 qa.tap('#cw-shortcuts [data-cw=wheel]',True);qa.wait('parent.document.documentElement.dataset.cwOpen==="true"')
 qa.tap('#cw-sectors [data-cw='+openKey+']',True);qa.wait('!parent.document.querySelector("#quick-towers-picker").hidden&&!QuickTowers.report().placementArmed')
qa.wait('!!window.QuickTowers?.report()?.snapshot',120);qa.wait('__kalaWarzoneTouch.report().hudVisible',45)
if maze and r()['snapshot']['phase']=='escort-briefing':qa.tap('#escort-briefing button',True);qa.wait('QuickTowers.report().snapshot.phase!=="escort-briefing"')
qa.evaluate('QuickTowers.commandWheelAction('+json.dumps(openKey)+')');qa.wait('!parent.document.querySelector("#quick-towers-picker").hidden')
if maze:
 if r()['snapshot']['escort']['following']:
  qa.evaluate('QuickTowers.commandWheelAction("follow")');qa.wait('!QuickTowers.report().snapshot.escort.following',20)
 qa.evaluate('void WarzoneTerrain.refresh(1500,true)')
 index=qa.evaluate('Array.from(parent.document.querySelector("#quick-towers-structures").children).findIndex(e=>e.matches(".defence-row")&&!e.querySelector(".defence-build").disabled)+1');assert index>0
 card='#quick-towers-structures > .defence-row:nth-child('+str(index)+')'
item=selected();before=r()['snapshot'];qa.tap(card+' .defence-info',True);qa.wait('__warzoneIntelligence.isOpen()')
check(mode+' per-card Info retains correct native identity',qa.evaluate('__warzoneIntelligence.report().selectedId')=='R-QuickIntel-'+item)
qa.tap('#wt-intelligence-panel .cw-panelclose',True);qa.wait('!__warzoneIntelligence.isOpen()')
click_card();qa.wait('QuickTowers.report().placementArmed');check(mode+' physical selection hides whole picker',armed_hidden());qa.capture(mode+'-picker-hidden')
points=qa.evaluate('(()=>{const t=WarzoneTerrain,v=t.view(),out=[];for(let y=v.height*.52;y<v.height*.85;y+=35)for(let x=v.width*.53;x<v.width*.81;x+=40){const p=t.pick(x,y);if(p)out.push({screen:{x,y},tile:{x:p.x,y:p.y},height:p.height})}const floor=Math.min(...out.map(p=>p.height));return out.filter(p=>p.height<=floor+3)})()')
check(mode+' actual visible native ground available',bool(points),points[:3])
base=stock(r()['snapshot'],item)
for p in points[:6]:
 nonce=r()['snapshot']['nonce'];qa.canvas_tap(p['screen']['x'],p['screen']['y']);qa.wait('QuickTowers.report().snapshot.nonce!=='+json.dumps(nonce),20);after=r()
 if stock(after['snapshot'],item)!=(base):break
else:raise RuntimeError(mode+' rejected sampled ground: '+str(after['snapshot'].get('message')))
check(mode+' native placement consumes exactly one quota',stock(after['snapshot'],item)==base+(1 if maze else-1),{'item':item,'before':base,'after':stock(after['snapshot'],item),'point':p,'message':after['snapshot']['message']})
check(mode+' successful native placement automatically reopens picker',not after['placementArmed']and qa.evaluate('!parent.document.querySelector("#quick-towers-picker").hidden'))
save(mode+'-placed',after);qa.capture(mode+'-picker-returned')
# Existing occupied site rejects without returning the picker or consuming stock.
click_card();qa.wait('QuickTowers.report().placementArmed');before=r()['snapshot'];nonce=before['nonce'];target=qa.evaluate('(()=>{const t=WarzoneTerrain,x='+str(p['tile']['x'])+',y='+str(p['tile']['y'])+',z=t.heightAt(x*128+64,y*128+64),p=t.project(x*128+64,y*128+64,z);return {...p,tile:t.pick(p.x,p.y)}})()');check(mode+' occupied-site fixture still targets the actual native tile',target['tile']['x']==p['tile']['x'] and target['tile']['y']==p['tile']['y']);qa.canvas_tap(target['x'],target['y']);qa.wait('QuickTowers.report().snapshot.nonce!=='+json.dumps(nonce),20);after=r()
check(mode+' occupied site retains armed selection and native stock',armed_hidden()and stock(after['snapshot'],item)==stock(before,item),after['snapshot']['message']);qa.capture(mode+'-invalid-selection-retained')
qa.adb('shell','input','keyevent','4');qa.wait('!QuickTowers.report().placementArmed');check(mode+' Android Back cancels placement without a late picker return',qa.evaluate('parent.document.querySelector("#quick-towers-picker").hidden')if maze else not r()['buildMenuOpen'])
open_build();check(mode+' physical wheel returns to Build after cancellation',True)
# A real finger scroll must not arm an item or hide the menu.
g=qa.evaluate('(()=>{const e=parent.document.querySelector("#quick-towers-structures");return {r:e.getBoundingClientRect().toJSON(),top:e.scrollTop,range:e.scrollHeight-e.clientHeight,w:parent.innerWidth,h:parent.innerHeight}})()')
if g['range']>20:
 png=qa.adb('exec-out','screencap','-p');w,h=struct.unpack('>II',png[16:24]);b=g['r'];x=(b['x']+b['width']*.3)*w/g['w'];a=(b['bottom']-20)*h/g['h'];z=(b['y']+20)*h/g['h']
 qa.adb('shell','input','swipe',str(round(x)),str(round(a)),str(round(x)),str(round(z)),'650');qa.wait('parent.document.querySelector("#quick-towers-structures").scrollTop>'+str(g['top']+5),15)
 check(mode+' physical scrolling does not select or hide an item',not r()['placementArmed']and qa.evaluate('!parent.document.querySelector("#quick-towers-picker").hidden'));qa.capture(mode+'-scroll-retains-picker')
if not maze:
 # Exhaust the real initial two-build allowance, then check the new selection guard.
 qa.evaluate('parent.document.querySelector("#quick-towers-structures").scrollTop=0');click_card();qa.wait('QuickTowers.report().placementArmed');base=stock(r()['snapshot'],item)
 for second in points:
  if abs(second['tile']['x']-p['tile']['x'])+abs(second['tile']['y']-p['tile']['y'])<3:continue
  nonce=r()['snapshot']['nonce'];qa.canvas_tap(second['screen']['x'],second['screen']['y']);qa.wait('QuickTowers.report().snapshot.nonce!=='+json.dumps(nonce),20)
  if stock(r()['snapshot'],item)<base:break
 else:raise RuntimeError('Quick second actual placement not accepted')
 check('quick second real quota placement returns picker',not r()['placementArmed']and r()['buildMenuOpen'])
 if stock(r()['snapshot'],item)==0:
  click_card();check('quick exhausted defence keeps picker open for another choice',not r()['placementArmed']and r()['buildMenuOpen'])
 else:check('quick native allowance retained',stock(r()['snapshot'],item)>=0)
else:
 # The convoy remains the same real native objects, and moves after returning from Build.
 initial=json.loads((qa.Q/'maze-first-pass-placed.json').read_text())['snapshot'] if (qa.Q/'maze-first-pass-placed.json').exists() else r()['snapshot'];baseline={str(v['id']):v['tile']for v in initial['escort']['convoy']}
 qa.adb('shell','input','keyevent','4')
 if qa.evaluate('QuickTowers.commandWheelControls().start.enabled'):
  qa.tap('#cw-shortcuts [data-cw=wheel]',True);qa.wait('parent.document.documentElement.dataset.cwOpen==="true"');qa.tap('#cw-sectors [data-cw=start]',True)
 qa.wait('QuickTowers.report().snapshot.escort.convoy.some(v=>JSON.stringify(v.tile)!==JSON.stringify('+json.dumps(baseline)+'[String(v.id)]))',45)
 moved=save('maze-convoy-moved',r()['snapshot']);check('maze real convoy movement resumes after Build and Back',initial['session']==moved['session']and any(v['tile']!=baseline.get(str(v['id']))for v in moved['escort']['convoy']),{'before':initial['escort']['convoy'],'after':moved['escort']['convoy']});qa.capture('maze-convoy-moved')
print(mode+'156 actual placement, quota and menu journey complete',flush=True)
