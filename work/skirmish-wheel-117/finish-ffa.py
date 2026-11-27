from test117 import *
ui.tap('Cancel');ready()
s=saved();check('ffa native Save finishes and resumes',s['phase']=='saved' and not s['error'] and s['persistenceCompleted']>0,s)
mainwheel();check('ffa input restored after menu services',state()['wheel']['open'])
ui.adb('shell','wm','size','1280x720');s=wait(lambda s:s['wheel']['viewport'][0]<1000 and s['wheel']['open']);initial=geometry(s);shot('ffa-compact-main')
menu();s=state();check('ffa compact menu shares footprint',geometry(s)==initial and not s['sideMenu'] and not s['headerActions'],s);shot('ffa-compact-menu');tap('#cw-centre');wait(lambda s:s['wheel']['open'] and not s['wheel']['menu'])
ui.adb('shell','wm','size','2400x1080');wait(lambda s:s['wheel']['viewport'][0]>1000);tap('#cw-centre');wait(lambda s:not s['wheel']['open']);leave_battle('ffaSetup')
print('FFA remaining checks complete without repeating the passing panel journey.',flush=True)
