import qa,json
from ffa_check import check,save,report,point,preview,select
import ffa_check
qa.adb('shell','wm','size','1280x720');qa.wait('parent.innerWidth<1200',20)
qa.evaluate('__warzoneCommands.open("build")');qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().selectingTrucks')
s=select('PillBox5');before=ffa_check.lastScroll
for x,y in [(13,18),(13,17),(12,17),(12,18),(22,18)]:
 p=point(x,y)
 if p and 20<p['x']<qa.evaluate('innerWidth')-180 and 60<p['y']<qa.evaluate('innerHeight')-40 and preview(s,x,y)['ok']:break
else:raise RuntimeError('No compact reachable site')
qa.capture('ffa-compact-picker-hidden');qa.canvas_tap(p['x'],p['y']);qa.wait('__warzoneCommands.report().buildOpen&&__warzoneCommands.report().siteChecks===0',30)
after=qa.evaluate('parent.document.getElementById("wt-sidebar-catalogue").scrollTop');r=save('ffa-compact-returned',report());job=next(j for j in r['snapshot']['jobs']if j['itemId']=='PillBox5'and j['x']==x and j['y']==y)
check('FFA compact exact category scroll restored after accepted placement',abs(before-after)<2,{'before':before,'after':after})
check('FFA compact menu stays in viewport',qa.evaluate('(()=>{const r=parent.document.getElementById("wt-build-sidebar").getBoundingClientRect();return r.x>=0&&r.y>=0&&r.right<=parent.innerWidth+1&&r.bottom<=parent.innerHeight+1})()'))
qa.capture('ffa-compact-picker-returned');qa.wait('__warzoneCommands.report().snapshot.finishedBuilds.some(j=>j.id==='+json.dumps(job['id'])+')',90)
check('FFA compact normal native construction completes',True);save('ffa-compact-completed',report())
qa.adb('shell','wm','size','2400x1080');qa.wait('parent.innerWidth>1200');qa.capture('ffa-wide-restored')

