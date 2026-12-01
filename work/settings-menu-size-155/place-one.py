"""One real order through the resized card and projected terrain; reuse existing trucks."""
import qa,json
qa.tap('#wt-build-sidebar [data-category=DEFENCES]',True)
qa.tap('#wt-sidebar-catalogue [data-build=PillBox1]',True);qa.wait('__warzoneCommands.report().placement==="PillBox1"')
s=qa.evaluate('__warzoneCommands.report()');workers=s['nativeBuildGroup'];assert workers,'No observed selected native constructors'
t=next(t for t in s['snapshot']['trucks']if t['id']in workers)
points=qa.evaluate("(()=>{const t=WarzoneTerrain,r=parent.document.querySelector('#wt-build-sidebar').getBoundingClientRect(),v=t.view(),out=[];for(const dx of [3,-3,5,-5])for(const dy of [-2,-4,2,4]){const x=TX+dx,y=TY+dy,z=t.heightAt(x*128+64,y*128+64),p=z===null?null:t.project(x*128+64,y*128+64,z);if(p&&p.x>r.right+25&&p.x<v.width-160&&p.y>90&&p.y<v.height-50)out.push({x,y,screen:p})}return out})()".replace('TX',str(t['x'])).replace('TY',str(t['y'])))
assert points,'No observed on-screen sites'
for p in points[:8]:
    reply=qa.h['command']('preview-build',{'itemId':'PillBox1','x':p['x'],'y':p['y'],'workerIds':workers,'session':s['session']})
    if reply['ok']:break
else:raise RuntimeError('Sampled existing constructors have no reachable native build site')
qa.canvas_tap(p['screen']['x'],p['screen']['y'])
qa.wait('__warzoneCommands.report().snapshot.jobs.some(j=>j.itemId==="PillBox1"&&j.x==='+str(p['x'])+'&&j.y==='+str(p['y'])+')',25)
placed=qa.evaluate('__warzoneCommands.report()');job=next(j for j in placed['snapshot']['jobs']if j['itemId']=='PillBox1'and j['x']==p['x']and j['y']==p['y']);assert job['workers']
qa.Q.joinpath('physical-native-order.json').write_text(json.dumps({'apkSHA256':json.loads((qa.Q/'INSTALLED.json').read_text())['sha256'],'site':p,'workers':workers,'nativeJob':job,'seeded':False},indent=2));qa.capture('physical-native-order')
qa.wait('__warzoneCommands.report().snapshot.finishedBuilds.some(j=>j.id==='+json.dumps(job['id'])+')||__warzoneCommands.report().snapshot.jobs.some(j=>j.id==='+json.dumps(job['id'])+'&&j.status==="done")',90)
qa.Q.joinpath('physical-native-completed.json').write_text(json.dumps(qa.evaluate('__warzoneCommands.report().snapshot'),indent=2));qa.capture('physical-native-completed')
print('PASS actual card/ground taps produced and completed a native build with existing constructors',flush=True)
