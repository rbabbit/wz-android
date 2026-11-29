"""Physical designer -> new blueprint -> factory -> native production. No blueprint insertion."""
import qa,json,time
Q=qa.Q
checks=[]
def check(name,detail):
    checks.append({'name':name,'passed':True,'detail':detail});print('PASS '+name,flush=True)
    (Q/'designer-mp-checks.json').write_text(json.dumps({'apkSHA256':'db42de790cb451b723ed5a2eaee04485be69a4bca66c258bc5d54c8426c6f48c','fixture':'normal private multiplayer T4, existing authored factories, no seeded blueprint/aircraft','checks':checks},indent=2))
def wait(code,test,seconds=12):
    end=time.monotonic()+seconds;v=None
    while time.monotonic()<end:
        v=qa.ev(code)
        if test(v):return v
        time.sleep(.15)
    raise RuntimeError(str(v)[:1200])
def click(selector):
    result=qa.ev('''JSON.stringify((()=>{for(const old of document.querySelectorAll('#qa142-designer-tap'))old.removeAttribute('id');const b=[...document.querySelectorAll(SELECTOR)].find(e=>e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0);if(!b)return {missing:true};b.scrollIntoView({block:'center',inline:'center'});b.id='qa142-designer-tap';return {disabled:b.disabled,text:b.textContent}})())'''.replace('SELECTOR',json.dumps(selector)),True)
    assert result and not result.get('missing') and not result.get('disabled'),(selector,result)
    qa.button('qa142-designer-tap')
def fields():return qa.ev('JSON.stringify({body:document.getElementById("wt-design-body")?.value,propulsion:document.getElementById("wt-design-propulsion")?.value,weapon:document.querySelector("[data-turret]")?.value,saveDisabled:document.getElementById("wt-save-design")?.disabled,status:document.getElementById("wt-design-valid")?.textContent})',True)
before=qa.ev('JSON.stringify({saved:window.__warzoneCommands.report().saved.map(d=>d.id),air:window.__warzoneCommands.report().snapshot.vtol.aircraft,vtol:window.__warzoneCommands.report().snapshot.vtol})')
assert before['vtol']['factoryLimit']>0 and before['vtol']['factories'] and before['vtol']['propulsionAvailable'],before
qa.ev('window.__warzoneCommands.openFactory(160291);true')
click('[data-page="design"]')
wait('window.__warzoneCommands.report().page',lambda v:v=='design')
click('[data-part="Body1REC"][data-slot="body"]')
click('[data-step="propulsion"]')
click('[data-part="V-Tol"][data-slot="propulsion"]')
click('[data-step="0"]')
click('[data-part="MG1-VTOL"][data-slot="0"]')
end=time.monotonic()+12
while time.monotonic()<end:
    f=fields()
    if f and not f['saveDisabled']:break
    time.sleep(.15)
assert f['body']=='Body1REC' and f['propulsion']=='V-Tol' and f['weapon']=='MG1-VTOL' and not f['saveDisabled'],f
check('New VTOL assembled through physical designer component choices and native validation',f)
qa.save('designer-mp-new-valid',f)
click('#wt-save-design')
wait('window.__warzoneCommands.report().page',lambda v:v=='saved')
created=qa.ev('JSON.stringify(window.__warzoneCommands.report().saved)')
created=[d for d in created if d['id'] not in before['saved']]
assert len(created)==1 and created[0]['body']=='Body1REC' and created[0]['propulsion']=='V-Tol' and created[0]['turrets']==['MG1-VTOL'],created
d=created[0]
check('Physical Save Blueprint persists the newly designed aircraft',d);qa.save('designer-mp-new-saved',d)
click('[data-produce-design='+json.dumps(d['id'])+']')
r=wait('JSON.stringify({page:window.__warzoneCommands.report().page,factory:window.__warzoneCommands.report().factory})',lambda v:v['page']=='factory')
assert r['factory'] in before['vtol']['factories'],r
check('New blueprint Use opens a compatible native VTOL factory',r)
click('[data-produce='+json.dumps(d['id'])+']')
v=wait('JSON.stringify({air:window.__warzoneCommands.report().snapshot.vtol.aircraft,history:window.__warzoneCommands.report().history.slice(-5)})',lambda v:len(v['air'])>len(before['air']),55)
assert any(h['action']=='queue-production' and h['ok'] for h in v['history']),v
check('Physical Manufacture builds the newly designed VTOL in multiplayer',v);qa.save('designer-mp-manufactured',v)
# Remove only the uniquely created test blueprint, preserving every pre-existing library entry.
qa.ev('window.AndroidMultiplayer.deleteDesign('+json.dumps(d['id'])+');window.__warzoneCommands.reloadBlueprints();true')
