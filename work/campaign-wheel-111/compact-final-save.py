from qa111 import *
ui.adb('shell','wm','size','1280x720');wait(lambda s:s['wheel']['viewport'][0]<1200)
mainwheel();tap('#cw-sectors [data-cw=patrol]');mainwheel();tap('#cw-sectors [data-cw=combat]')
a=mainwheel();shot('delivery-main-compact');b=menu();shot('delivery-menu-compact');check('Compact wheel replacement same bounds',a['wheelRect']==b['wheelRect'])
check('Compact labels stay inside viewport',all(0<=x['rect']['left'] and x['rect']['right']<=b['wheel']['viewport'][0] and x['rect']['bottom']<=b['wheel']['viewport'][1] for x in b['sectors']),b['sectors'])
# Inspect real clipped hit regions at outer points away from label centres.
hits=e("(()=>{let bs=[...document.querySelectorAll('#cw-sectors button')],r=document.getElementById('cw-wheel').getBoundingClientRect(),n=bs.length;return JSON.stringify(bs.map((b,i)=>{let a=(i*360/n-90)*Math.PI/180,x=r.x+r.width*(.5+.43*Math.cos(a)),y=r.y+r.height*(.5+.43*Math.sin(a));return {key:b.dataset.cw,hit:document.elementFromPoint(x,y)?.closest('[data-cw]')?.dataset.cw};}));})()")
check('Compact full-wedge hit regions',all(x['key']==x['hit'] for x in hits),hits)
tap('#cw-centre');wait(lambda s:s['wheel']['open'] and not s['wheel']['menu']);ui.back();wait(lambda s:not s['wheel']['open'])
menu();tap('#cw-sectors [data-cw=save]');end=time.time()+25
while time.time()<end:
 s=e("(()=>{let s=document.getElementById('warzone-game-frame').contentWindow.WarzoneSavedGames.report();return JSON.stringify({savedId:s.savedId,error:s.error,busy:s.busy});})()")
 if s and not s['busy'] and (s.get('savedId') or s.get('error')):break
 time.sleep(.3)
check('Final APK Campaign save from new wheel',bool(s.get('savedId') and not s.get('error')),s);(Q/'final-campaign-save.json').write_text(json.dumps(s,indent=2))
ui.back();print('RETURN',ui.labels()[-5:],flush=True)
