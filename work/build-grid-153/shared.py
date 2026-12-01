from checks import *
import sys
name=sys.argv[1]
qa.wait('!!window.__warzoneCommands?.report()?.snapshot&&window.__kalaWarzoneTouch?.report()?.hudVisible',120)
if not name.startswith('mp'):
 end=time.monotonic()+30
 while qa.h['route']('state')['loadingOverlay'] is not None:
  if time.monotonic()>end:raise RuntimeError('Native loading cover remains visible')
  time.sleep(.2)
else:qa.wait('parent.PcMultiplayerSession.phase==="game"')
qa.evaluate('__warzoneCommands.open("build")');qa.wait('__warzoneCommands.report().buildOpen')
qa.wait('!__warzoneCommands.report().selectingTrucks&&!__warzoneCommands.report().sidebarOpening')
g=grid_check('delivery-'+name+'-build')
check(name+' no ALL or duplicate strip',qa.evaluate('!parent.document.querySelector("#wt-build-sidebar [data-category=ALL]")&&getComputedStyle(parent.document.querySelector("#wt-build-sidebar>header")).display==="none"'))
save('delivery-'+name+'-native','({snapshot:__warzoneCommands.report().snapshot,report:__warzoneCommands.report(),previews:WarzoneUnitPreviews.report()})')
if g['scrollHeight']>g['clientHeight']+20:
 before=qa.evaluate('JSON.stringify(__warzoneCommands.report().snapshot.jobs)');swipe();after=qa.evaluate('JSON.stringify(__warzoneCommands.report().snapshot.jobs)')
 check(name+' touch scroll keeps construction queue',before==after)
 qa.evaluate('parent.document.querySelector("#wt-sidebar-catalogue").scrollTop=0')
for category in ['STRUCTURES','MODULES','DEFENCES']:
 qa.tap('#wt-build-sidebar [data-category='+category+']',True)
 qa.wait('parent.document.querySelector("#wt-sidebar-catalogue").dataset.category==='+json.dumps(category))
 # Missing technologies remain unavailable; a short native catalogue stays short.
 qa.wait('(()=>{const es=Array.from(parent.document.querySelectorAll("#wt-sidebar-catalogue [data-wz-unit-preview]"));return es.slice(0,4).every(e=>e.dataset.previewState==="ready")})()',40)
 save('delivery-'+name+'-'+category,'({category:parent.document.querySelector("#wt-sidebar-catalogue").dataset.category,cards:Array.from(parent.document.querySelectorAll("#wt-sidebar-catalogue>button")).map(e=>({id:e.dataset.build,name:e.querySelector("strong").textContent,cost:e.querySelector(":scope>small").textContent,ready:e.querySelector("[data-wz-unit-preview]").dataset.previewState})),previews:WarzoneUnitPreviews.report()})')
 qa.capture('delivery-'+name+'-'+category)
for i in range(2):
 qa.tap('#wt-build-sidebar .cw-inline-close',True);qa.wait('!__warzoneCommands.report().buildOpen')
 qa.evaluate('__warzoneCommands.open("build")');qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().sidebarOpening')
 check(name+' physical close/reopen '+str(i+1),True)
qa.capture('delivery-'+name+'-reopened');qa.tap('#wt-build-sidebar .cw-inline-close',True);qa.wait('!__warzoneCommands.report().buildOpen')
print(name+' BUILD PATH PASSED',flush=True)
