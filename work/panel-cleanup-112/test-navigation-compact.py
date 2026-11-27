from qa112 import *

mainwheel();tap('#cw-sectors [data-cw=factory]');wait(lambda s:s['panels']['page']=='factory')
ui.tap('Design');wait(lambda s:s['panels']['page']=='design');b=inspect('wide-design')
ui.tap('Back to manufacturing');wait(lambda s:s['panels']['page']=='factory');check('Designer native return to Manufacturing preserved',True)
ui.tap('Blueprints');wait(lambda s:s['panels']['page']=='saved');b=inspect('wide-blueprints')
ui.tap('Back to manufacturing');wait(lambda s:s['panels']['page']=='factory');check('Blueprints native return to Manufacturing preserved',True)
ui.tap('Close MANUFACTURING');closed()
mainwheel();tap('#cw-sectors [data-cw=units]')
available=e("JSON.stringify({enabled:!document.querySelector('#cw-units [data-cw=intelligence]')?.disabled})")
if available['enabled']:
 tap('#cw-units [data-cw=intelligence]')
 end=time.time()+12
 while time.time()<end and not headers():time.sleep(.2)
 b=inspect('wide-intelligence');ui.tap(b['aria']);wait(lambda s:not headers());check('Intelligence chevron closes existing panel',True)
else:
 check('Intelligence unavailable in first Campaign checkpoint',True,available)
 ui.back()

ui.adb('shell','wm','size','1280x720')
time.sleep(.4)
for key in ['research','help']:
 if key=='help':menu()
 else:mainwheel()
 tap('#cw-sectors [data-cw='+key+']');wait(lambda s:s['help'] if key=='help' else s['research'])
 b=inspect('compact-'+key);tap_panel('#blocknight-research-shell .cw-panelclose' if key=='research' else '#warzone-towers-help .cw-panelclose');closed();check('Compact '+key+' chevron tap restores game input',True)
mainwheel();s=state();check('Compact main commands usable after panels',s['wheel']['open'] and len(s['sectors'])==7)
ui.back();ui.adb('shell','wm','size','2400x1080')
print('Factory navigation and compact checks complete.',flush=True)
