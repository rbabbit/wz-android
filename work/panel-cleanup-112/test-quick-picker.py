from qa112 import *
ui.tap('PLAY LEVEL 1')
wait(lambda s:s.get('wheel',{}).get('mode')=='quick' and any(x['key']=='t1' and x['enabled'] for x in s['sectors']),90)
for name,size in [('wide',None),('compact','1280x720')]:
 if size:ui.adb('shell','wm','size',size)
 mainwheel();tap('#cw-sectors [data-cw=t1]')
 wait(lambda s:e("JSON.stringify(document.getElementById('warzone-game-frame')?.contentWindow.QuickTowers?.report?.().buildMenuOpen)")==True)
 discreet('.cw-quick-picker-close','quick-build-picker-'+name)
 tap_panel('.cw-quick-picker-close')
 wait(lambda s:e("JSON.stringify(document.getElementById('warzone-game-frame')?.contentWindow.QuickTowers?.report?.().buildMenuOpen)")==False)
 mainwheel();check('Quick '+name+' picker chevron restores wheel input',state()['wheel']['open']);ui.back()
ui.adb('shell','wm','size','2400x1080')
print('Quick Game picker verification complete.',flush=True)
