import qa,json
from ffa_check import check,save,report,point
qa.evaluate('void __warzoneCommands.selectMode()');qa.wait('!__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().exitingBuild')
pending=qa.evaluate('(()=>{__warzoneCommands.open("build");__warzoneCommands.beginPlacement("PillBox1");const r=__warzoneCommands.report();return {open:r.buildOpen,pending:r.pendingItem,selecting:r.selectingTrucks,group:r.nativeBuildGroup}})()')
check('FFA live pending constructor handoff leaves picker visible',pending['open'] and pending['pending']=='PillBox1' and pending['selecting'],pending)
qa.wait('__warzoneCommands.report().placement==="PillBox1"&&!__warzoneCommands.report().pendingItem&&!__warzoneCommands.report().selectingTrucks&&!__warzoneCommands.report().buildOpen',25)
confirmed=report();check('FFA live pending handoff arms only confirmed native constructor IDs',bool(confirmed['nativeBuildGroup']) and all(t['selected']for t in confirmed['snapshot']['trucks']if t['id']in confirmed['nativeBuildGroup']),confirmed['nativeBuildGroup']);save('ffa-live-constructor-handoff',{'pending':pending,'confirmed':confirmed})
qa.adb('shell','input','keyevent','4');qa.wait('!__warzoneCommands.report().placement&&!__warzoneCommands.report().exitingBuild')
qa.evaluate('void __warzoneCommands.selectNearbyTrucks()');qa.wait('!__warzoneCommands.report().selectingTrucks&&__warzoneCommands.report().snapshot.trucks.some(t=>t.selected)',25)
before=report()['snapshot'];ids=[t['id']for t in before['trucks']if t['selected']];check('FFA normal native constructors remain selectable after menu returns',bool(ids),ids)
p=point(8,18);assert p and p['pick']['x']==8 and p['pick']['y']==18
qa.canvas_tap(p['x'],p['y']);qa.wait('__warzoneCommands.report().snapshot.trucks.some(t=>t.selected&&t.order===2)',20)
issued=report()['snapshot'];check('FFA physical ground tap reaches native MOVE after Build returns',any(t['id']in ids and t['order']==2 for t in issued['trucks']),issued['trucks'])
positions={str(t['id']):[t['x'],t['y']]for t in before['trucks']if t['id']in ids}
qa.wait('__warzoneCommands.report().snapshot.trucks.some(t=>'+json.dumps(ids)+'.includes(t.id)&&JSON.stringify([t.x,t.y])!==JSON.stringify('+json.dumps(positions)+'[String(t.id)]))',30)
after=report()['snapshot'];check('FFA constructors physically move after placement and Back',True,after['trucks']);save('ffa-native-movement-restored',{'before':before,'issued':issued,'after':after,'seeded':False});qa.capture('ffa-movement-restored')
qa.tap('#cw-shortcuts [data-cw=stop]',True);qa.wait('__warzoneCommands.report().snapshot.trucks.filter(t=>'+json.dumps(ids)+'.includes(t.id)).every(t=>t.order===0||t.order===1)',25)
check('FFA physical Stop reaches the selected native trucks',True);qa.wait('!__kalaWarzoneTouch.report().pendingClicks',15)
check('FFA battle input is visible and released',qa.evaluate('__kalaWarzoneTouch.report().hudVisible&&!parent.document.getElementById("warzone-game-frame").inert'))
