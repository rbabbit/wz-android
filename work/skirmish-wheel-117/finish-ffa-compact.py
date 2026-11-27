from test117 import *
s=viewport(1280,720);initial=geometry(s);shot('ffa-compact-main')
menu();s=state();check('ffa compact menu shares footprint',geometry(s)==initial and not s['sideMenu'] and not s['headerActions'],s);shot('ffa-compact-menu');tap('#cw-centre');wait(lambda s:s['wheel']['open'] and not s['wheel']['menu'])
ui.adb('shell','wm','size','2400x1080');viewport(2400,1080);tap('#cw-centre');wait(lambda s:not s['wheel']['open']);leave_battle('ffaSetup')
print('FFA compact and normal Android return checks complete.',flush=True)
