from qa112 import *
b=headers()[0];point=tap_panel('#blocknight-research-shell .cw-panelclose');closed()
check('Compact research chevron tap restores game input',True,point)
(Q/'fixture-correction.json').write_text(json.dumps({'cause':'After resizing, UIAutomator exposed Close RESEARCH with [0,0][0,0]; old helper tapped 0,0 instead of visible icon.','correction':'Read real DOM button and frame geometry; map to the current physical viewport and issue adb input tap.','verified':True,'tap':point,'productCodeChange':False},indent=2))
menu();tap('#cw-sectors [data-cw=help]');wait(lambda s:s['help']);b=inspect('compact-help');tap_panel('#warzone-towers-help .cw-panelclose');closed();check('Compact help chevron tap restores game input',True)
mainwheel();s=state();check('Compact main commands usable after panels',s['wheel']['open'] and len(s['sectors'])==7)
ui.back();ui.adb('shell','wm','size','2400x1080')
print('Compact checks complete with real screen coordinates.',flush=True)
