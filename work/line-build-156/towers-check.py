import qa,json,time
from ffa_check import check,save,report,point,preview,select,drag
qa.wait('!!window.__warzoneCommands?.report()?.snapshot',120);qa.wait('__kalaWarzoneTouch.report().hudVisible',40)
qa.evaluate('__warzoneCommands.open("build")');qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().selectingTrucks')
s=select('PillBox1');save('towers-selected-before-check',s);workers=s['nativeBuildGroup'];check('Towers existing normal constructors retained',bool(workers),s['snapshot']['trucks'])
check('Towers physical item selection hides picker',not s['buildOpen'] and qa.evaluate('__warzoneCommands.isPlacement()'))
truck=next(t for t in s['snapshot']['trucks']if t['id']in workers)
clusters=qa.evaluate('(()=>{const t=WarzoneTerrain,v=t.view(),a=[];for(const dy of [-3,3,-5,5,-1,1])for(const dx of [0,-4,4,-7,7]){const x='+str(truck['x'])+'+dx,y='+str(truck['y'])+'+dy,p=[];for(const step of [0,2,4]){const X=x+step,z=t.heightAt(X*128+64,y*128+64),s=z===null?null:t.project(X*128+64,y*128+64,z);if(s&&s.x>50&&s.x<v.width-180&&s.y>90&&s.y<v.height-60)p.push({x:X,y,screen:s});}if(p.length===3)a.push(p);}return a})()')
assert clusters,'No on-screen native line fixture'
for group in clusters[:12]:
 if all(preview(s,p['x'],p['y'],'PillBox1')['ok']for p in group):break
else:raise RuntimeError('Sampled visible lines are not all reachable/clear')
save('towers-fixture',{'trucks':s['snapshot']['trucks'],'sites':group,'seeded':False});qa.capture('towers-picker-hidden')
drag(group[0]['screen'],group[-1]['screen']);qa.wait('!!__warzoneCommands.report().lastLine&&__warzoneCommands.report().buildOpen',35)
r=save('towers-line-accepted',report());line=r['lastLine'];check('Towers normal physical line accepts three spaced sites',line['accepted']==3 and line['rejected']==0,line)
check('Towers automatic picker return preserves native truck group',sorted(r['nativeBuildGroup'])==sorted(workers) and r['buildOpen'])
qa.capture('towers-picker-returned')
end=time.monotonic()+110;seen=[]
while time.monotonic()<end:
 r=report();snap=r['snapshot'];seen.append({'gameTime':snap['gameTime'],'jobs':snap['jobs'],'trucks':snap['trucks']})
 if any(j['status']=='blocked'for j in snap['jobs']):raise AssertionError('Unexpected Towers obstruction '+str(snap['jobs']))
 if all(any(j['x']==p['x']and j['y']==p['y']and j['itemId']=='PillBox1'for j in snap['finishedBuilds'])for p in group):break
 time.sleep(.4)
else:raise RuntimeError('Towers native line incomplete: '+str(snap['jobs']))
save('towers-line-observations',seen);save('towers-line-completed',r);check('Towers three real native structures complete',True,snap['finishedBuilds']);qa.capture('towers-line-completed')
# Return to the actual wheel twice without a different page clearing state.
for i in range(2):
 qa.tap('#wt-build-sidebar .cw-inline-close',True);qa.wait('!__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().exitingBuild')
 qa.tap('#cw-shortcuts [data-cw=wheel]',True);qa.wait('parent.document.documentElement.dataset.cwOpen==="true"')
 qa.tap('#cw-sectors [data-cw=build]',True);qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().selectingTrucks')
 check('Towers physical wheel Build close/reopen '+str(i+1),True)
qa.adb('shell','input','keyevent','4');qa.wait('!__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().exitingBuild')
qa.tap('#cw-shortcuts [data-cw=wheel]',True);qa.wait('parent.document.documentElement.dataset.cwOpen==="true"');check('Towers battlefield input restored after Android Back',True);qa.capture('towers-input-restored')
qa.adb('shell','input','keyevent','4')
print('Towers156 native line and physical navigation journey complete',flush=True)
