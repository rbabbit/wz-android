from checks import *
import sys
name=sys.argv[1]
qa.wait('!!window.__warzoneCommands?.report()?.snapshot&&window.__kalaWarzoneTouch?.report()?.hudVisible',120)
if name.startswith('mp'):
 qa.wait('parent.PcMultiplayerSession.phase==="game"&&parent.document.querySelector("#loading-cover").hidden',45)
 save('final-mp-presentation-ready','({phase:parent.PcMultiplayerSession.phase,events:parent.PcMultiplayerSession.events.slice(-12),native:parent.PcMultiplayerNative?.state,frames:__kalaWarzoneTouch.report().nativeRenderFrames})')
if not name.startswith('mp'):
 end=time.monotonic()+30
 while qa.h['route']('state')['loadingOverlay'] is not None:
  if time.monotonic()>end:raise RuntimeError('Native loading cover remains visible')
  time.sleep(.2)
presented_capture('final-'+name+'-before-build')
battlefield_check('final-'+name+'-before-build')
qa.evaluate('__warzoneCommands.open("build")')
qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().sidebarOpening&&!__warzoneCommands.report().selectingTrucks')
for category in ['DEFENCES','STRUCTURES','MODULES']:
 qa.tap('#wt-build-sidebar [data-category='+category+']',True)
 if qa.evaluate('parent.document.querySelectorAll("#wt-sidebar-catalogue>button").length'):break
if qa.evaluate('parent.document.querySelectorAll("#wt-sidebar-catalogue>button").length'):
 g=grid_check('final-'+name+'-build')
else:
 g=geometry();check(name+' native empty catalogue preserved',qa.evaluate('!!parent.document.querySelector("#wt-sidebar-catalogue .wt-empty")'),g)
 qa.capture('final-'+name+'-build')
check(name+' redundant header and ALL removed',qa.evaluate('!parent.document.querySelector("#wt-build-sidebar [data-category=ALL]")&&getComputedStyle(parent.document.querySelector("#wt-build-sidebar>header")).display==="none"'))
before=qa.evaluate('JSON.stringify(__warzoneCommands.report().snapshot.jobs)')
if g['scrollHeight']>g['clientHeight']+10:swipe()
check(name+' scroll issues no construction order',before==qa.evaluate('JSON.stringify(__warzoneCommands.report().snapshot.jobs)'))
qa.capture('final-'+name+'-scrolled')
qa.adb('shell','input','keyevent','4')
qa.wait('(()=>{const r=__warzoneCommands.report();return !r.buildOpen&&!r.exitingBuild&&!r.nativeClosing&&!r.sidebarOpening&&!r.selectingTrucks&&!r.headerRequest})()')
qa.tap('#cw-shortcuts [data-cw=wheel]',True)
qa.wait('parent.document.documentElement.dataset.cwOpen==="true"')
qa.tap('#cw-sectors [data-cw=build]',True)
qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().sidebarOpening')
check(name+' Android Back and physical wheel reopening',True)
qa.evaluate('parent.document.querySelector("#wt-sidebar-catalogue").scrollTop=0')
qa.capture('final-'+name+'-reopened')
save('final-'+name+'-native','({snapshot:__warzoneCommands.report().snapshot,previews:WarzoneUnitPreviews.report(),report:__warzoneCommands.report()})')
qa.tap('#wt-build-sidebar .cw-inline-close',True)
qa.wait('(()=>{const r=__warzoneCommands.report();return !r.buildOpen&&!r.exitingBuild&&!r.nativeClosing&&!r.sidebarOpening&&!r.headerRequest})()')
qa.capture('final-'+name+'-battlefield')
print(name+' FINAL BUILD SMOKE PASSED',flush=True)
