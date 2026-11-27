from qa112 import *
tap_panel('#cw-menu .cw-panelclose');wait(lambda s:not s['wheel']['menu']);mainwheel();check('Shared menu chevron restores wheel input',state()['wheel']['open']);ui.back()
ui.back();ui.wait('Return to main menu?');ui.tap('Return');ui.wait('Quick Game')
ui.tap('Quick Game');print('Quick Game setup labels:',json.dumps(ui.labels()[-14:]),flush=True)
