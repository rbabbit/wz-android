from qa112 import *
ui.tap('Maze Escort');ui.tap('CONTINUE');wait(lambda s:s.get('wheel',{}).get('mode')=='maze' and not e("JSON.stringify(document.getElementById('cw-root')?.hidden)"),90)
mainwheel();tap('#cw-sectors [data-cw=menu]');wait(lambda s:s['wheel']['menu'] and s['sideMenu'])
discreet('#cw-menu .cw-panelclose','maze-game-menu')
ui.tap('Close game menu');wait(lambda s:not s['wheel']['menu']);mainwheel();check('Shared menu chevron restores wheel input',state()['wheel']['open']);ui.back()
ui.back();ui.wait('Return to main menu?');ui.tap('Return');ui.wait('Quick Game')
ui.tap('Quick Game');print('Quick Game setup labels:',json.dumps(ui.labels()[-14:]),flush=True)
