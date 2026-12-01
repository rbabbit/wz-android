import qa,json,time,struct,sys
Q=qa.Q

def save(name,value):
 (Q/(name+'.json')).write_text(json.dumps(value,indent=2));return value

def check(name,ok,details=None):
 p=Q/'GAME-CHECKS.json';a=json.loads(p.read_text())if p.exists()else[];a.append({'check':name,'passed':bool(ok),'details':details,'apkSHA256':json.loads((Q/'INSTALLED.json').read_text())['sha256']});p.write_text(json.dumps(a,indent=2));print(('PASS 'if ok else'FAIL ')+name,flush=True)
 if not ok:raise AssertionError(name+': '+str(details))

def report():return qa.evaluate('__warzoneCommands.report()')
lastScroll=0
def select(item):
 global lastScroll
 lastScroll=qa.evaluate('(()=>{const g=parent.document.getElementById("wt-sidebar-catalogue"),b=g.querySelector("[data-build='+item+']");b.scrollIntoView({block:"nearest"});return g.scrollTop})()')
 qa.tap('#wt-sidebar-catalogue [data-build='+item+']',True)
 qa.wait('(()=>{const r=__warzoneCommands.report();return !r.selectingTrucks&&!r.pendingItem&&((r.placement==='+json.dumps(item)+'&&!r.buildOpen)||(r.buildOpen&&["stopped","empty"].includes(r.truckSelection?.phase)))})()',25)
 ready=report()
 if ready['buildOpen']:
  save('selection-handoff-retry',ready);check('Constructor handoff failure keeps the catalogue available',not ready['nativeBuildGroup'] and ready['buildOpen'],ready.get('truckSelection'))
  qa.capture('selection-handoff-keeps-picker');qa.tap('#wt-sidebar-catalogue [data-build='+item+']',True)
  qa.wait('__warzoneCommands.report().placement==='+json.dumps(item)+'&&!__warzoneCommands.report().selectingTrucks&&!__warzoneCommands.report().pendingItem&&!__warzoneCommands.report().buildOpen',25)
 return report()
def point(x,y):return qa.evaluate('(()=>{const t=WarzoneTerrain,x='+str(x)+',y='+str(y)+',z=t.heightAt(x*128+64,y*128+64),p=z===null?null:t.project(x*128+64,y*128+64,z);return p&&{...p,pick:t.pick(p.x,p.y)}})()')
def drag(a,b):
 f=qa.evaluate('({r:parent.document.getElementById("warzone-game-frame").getBoundingClientRect().toJSON(),w:parent.innerWidth,h:parent.innerHeight})');png=qa.adb('exec-out','screencap','-p');width,height=struct.unpack('>II',png[16:24])
 xy=lambda p:[round((p['x']+f['r']['x'])*width/f['w']),round((p['y']+f['r']['y'])*height/f['h'])]
 qa.adb('shell','input','swipe',*map(str,xy(a)+xy(b)),'1100')
def preview(s,x,y,item='PillBox5'):return qa.h['command']('preview-build',{'itemId':item,'x':x,'y':y,'workerIds':s['nativeBuildGroup'],'session':s['session']})
if __name__=='__main__':
 if '--after-line' not in sys.argv:
  qa.wait('!!window.__warzoneCommands?.report()?.snapshot',120);qa.wait('__kalaWarzoneTouch.report().hudVisible',45)
  qa.evaluate('__warzoneCommands.open("build")');qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().selectingTrucks')
  s=select('PillBox5');workers=s['nativeBuildGroup'];check('FFA four existing native trucks selected',len(workers)==4,workers)
  check('FFA selecting item hides picker and arms placement',qa.evaluate('parent.document.getElementById("wt-build-sidebar").hidden&&__warzoneCommands.isPlacement()'))
  scroll=lastScroll;qa.capture('ffa-selected-picker-hidden')
  check('FFA exact running script receives model reservation and line queue fix',qa.evaluate('(()=>{const s=Module.FS.readFile("/data/mp/tests/ffa-commands.js",{encoding:"utf8"});return s.includes("const job = wtcmd_nextBuild156(ids,droid);")&&s.includes("plan.job.linePlacement =")&&s.includes("wtcmd_buildSpacing156")})()'))
  a,b=point(17,18),point(21,18);check('FFA projected endpoints match actual native terrain tiles',a['pick']['x']==17 and a['pick']['y']==18 and b['pick']['x']==21 and b['pick']['y']==18,{'start':a,'end':b})
  check('FFA line start native preview reachable and clear',preview(s,17,18)['ok'])
  drag(a,b);qa.wait('!!__warzoneCommands.report().lastLine&&__warzoneCommands.report().buildOpen',35)
  r=save('ffa-line-accepted',report());line=r['lastLine'];check('FFA physical line uses native model spacing and accepts all three sites',line['accepted']==3 and line['rejected']==0 and [(p['x'],p['y'])for p in line['points']]==[(17,18),(19,18),(21,18)],line)
  check('FFA accepted line automatically restores picker and exact truck group',r['buildOpen'] and sorted(r['nativeBuildGroup'])==sorted(workers),r['nativeBuildGroup'])
  check('FFA category scroll survives hide and automatic return',abs(qa.evaluate('parent.document.getElementById("wt-sidebar-catalogue").scrollTop')-scroll)<2,scroll)
  check('FFA open picker disarms terrain placement',not qa.evaluate('__warzoneCommands.isPlacement()'))
  qa.capture('ffa-line-picker-returned')
 else:
  r=report();workers=r['nativeBuildGroup'];a=point(17,18);check('FFA returned picker retains selected card in view',qa.evaluate('(()=>{const g=parent.document.getElementById("wt-sidebar-catalogue"),a=g.getBoundingClientRect(),b=g.querySelector("[data-build=PillBox5]").getBoundingClientRect();return b.top>=a.top-1&&b.bottom<=a.bottom+1})()'))
 end=time.monotonic()+100;seen=[]
 while time.monotonic()<end:
  r=report();snap=r['snapshot'];seen.append({'gameTime':snap['gameTime'],'jobs':snap['jobs'],'trucks':snap['trucks']})
  if any(j['status']=='blocked'for j in snap['jobs']):raise AssertionError('Unexpected line obstruction '+str(snap['jobs']))
  if all(any(j['x']==x and j['y']==18 and j['itemId']=='PillBox5'for j in snap['finishedBuilds'])for x in [17,19,21]):break
  time.sleep(.4)
 else:raise RuntimeError('Native line did not complete: '+str(snap['jobs']))
 save('ffa-line-native-observations',seen);save('ffa-line-completed',r);check('FFA all three normal native structures complete without idle blocked head',True,snap['finishedBuilds'])
 check('FFA completion leaves returned picker open',r['buildOpen']);qa.capture('ffa-line-completed')
 # An occupied existing site must reject without discarding the chosen group.
 s=select('PillBox1');qa.canvas_tap(a['x'],a['y']);qa.wait('__warzoneCommands.report().siteChecks===0',20)
 r=report();check('FFA occupied terrain tap receives a genuine native rejection',any(j['action']=='queue-build'and not j['ok']for j in r['history']));check('FFA invalid site keeps picker hidden and selection armed',not r['buildOpen'] and r['placement']=='PillBox1' and sorted(r['nativeBuildGroup'])==sorted(workers));qa.capture('ffa-invalid-keeps-selection')
 # Cancel with the real Android Back key, then reopen directly twice.
 qa.adb('shell','input','keyevent','4');qa.wait('!__warzoneCommands.report().placement&&!__warzoneCommands.report().exitingBuild',25)
 check('FFA Back cancels armed placement without reopening picker',not report()['buildOpen'])
 for i in range(2):
  qa.evaluate('__warzoneCommands.open("build")');qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().selectingTrucks')
  qa.tap('#wt-build-sidebar .cw-inline-close',True);qa.wait('!__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().exitingBuild')
  check('FFA direct Build close/reopen cycle '+str(i+1),True)
 qa.evaluate('__warzoneCommands.open("build")');qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().selectingTrucks');s=select('PillBox1')
 for x,y in [(10,18),(11,18),(12,18),(9,18),(22,17)]:
  p=point(x,y)
  if p and 30<p['x']<980 and 100<p['y']<450 and preview(s,x,y,'PillBox1')['ok']:break
 else:raise RuntimeError('No clear observed single-site fixture')
 qa.canvas_tap(p['x'],p['y']);qa.wait('__warzoneCommands.report().buildOpen&&__warzoneCommands.report().siteChecks===0',30)
 r=save('ffa-single-accepted',report());job=next(j for j in r['snapshot']['jobs']if j['itemId']=='PillBox1'and j['x']==x and j['y']==y)
 check('FFA single placement automatically returns picker',r['buildOpen'],job)
 qa.wait('__warzoneCommands.report().snapshot.finishedBuilds.some(j=>j.id==='+json.dumps(job['id'])+')',90)
 save('ffa-single-completed',report());check('FFA normal single native construction completes after line',True);qa.capture('ffa-single-completed')
 print('FFA focused156 native journey complete',flush=True)
