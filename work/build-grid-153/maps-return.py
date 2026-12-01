"""Focused Maps return check with an explicit initial wheel state."""
from checks import *
import runpy
ready='(()=>{const r=__warzoneCommands.report();return !r.buildOpen&&!r.exitingBuild&&!r.nativeClosing&&!r.sidebarOpening&&!r.selectingTrucks&&!r.headerRequest})()'
try:
 runpy.run_path(str(Q/'maps-launch.py'),run_name='__main__')
 qa.wait('!!__kalaWarzoneTouch?.report()?.hudVisible',60)
 initial=save('maps-return-initial-wheel','({wheel:parent.WarzoneCommandWheel.report(),open:parent.document.documentElement.dataset.cwOpen})')
 # A programmatically opened Build page does not own the wheel's open state.
 qa.evaluate('void parent.WarzoneCommandWheel.invoke("close")')
 qa.wait('parent.document.documentElement.dataset.cwOpen!=="true"',15)
 qa.evaluate('void __warzoneCommands.selectMode()');qa.wait(ready,25)
 qa.evaluate('__warzoneCommands.open("build")')
 qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().sidebarOpening&&!__warzoneCommands.report().selectingTrucks')
 qa.adb('shell','input','keyevent','4');qa.wait(ready,25)
 before=save('maps-return-before-wheel','({commands:__warzoneCommands.report(),wheel:parent.WarzoneCommandWheel.report(),open:parent.document.documentElement.dataset.cwOpen})')
 qa.tap('#cw-shortcuts [data-cw=wheel]',True)
 qa.wait('parent.document.documentElement.dataset.cwOpen==="true"',15)
 qa.tap('#cw-sectors [data-cw=build]',True)
 qa.wait('__warzoneCommands.report().buildOpen&&!__warzoneCommands.report().sidebarOpening&&!__warzoneCommands.report().selectingTrucks')
 check('maps Android Back and physical wheel reopening',True)
 qa.capture('final-maps-reopened')
 save('final-maps-native','({snapshot:__warzoneCommands.report().snapshot,previews:WarzoneUnitPreviews.report(),report:__warzoneCommands.report()})')
 qa.tap('#wt-build-sidebar .cw-inline-close',True);qa.wait(ready,25)
 presented_capture('final-maps-battlefield');battlefield_check('final-maps-battlefield')
 p=Q/'FINAL-MODES.json';modes=json.loads(p.read_text());modes['maps']={'scriptPassed':True,'apkSha256':candidate,'fixtureRecovery':'Grid/scroll retained from preceding same-APK session. Focused Back/wheel/Build return repeated with explicit initial closed-wheel state in a new normal downloaded-map session.'};p.write_text(json.dumps(modes,indent=2))
 print('MAPS FOCUSED RETURN PASSED',flush=True)
finally:
 runpy.run_path(str(Q/'maps-restore.py'),run_name='__main__')
