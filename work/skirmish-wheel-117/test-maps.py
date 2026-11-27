from test117 import *
ui.tap('FFA');routes.wait(lambda s:s['ffaSetup'] is not None);route_tap('MAPS')
r=routes.wait(lambda s:s.get('mapsSetup') is not None and s.get('selectedMapId') and any(b['text'] in ['DOWNLOAD & PLAY','PLAY','WATCH AD TO PLAY TODAY'] and b['enabled'] for b in s['controls']),45)
(Q/'maps-before-access.json').write_text(json.dumps(r,indent=2))
# Isolated QA daily-access fixture, restored after the UI journey. No purchases/credits.
r=routes.native('grant-maps');check('Maps daily access fixture prepared',bool(r.get('selectedMapId')),{'id':r.get('selectedMapId'),'name':r.get('selectedMapName')})
label=next(b['text'] for b in reversed(r['controls']) if b['text'] in ['DOWNLOAD & PLAY','PLAY'] and b['enabled']);route_tap(label)
s=ready();check('Downloaded Maps launch uses selected map',s['ffa']['map']==r['selectedMapId'],s['ffa'])
journey('maps',True);leave_battle('mapsSetup')
r=routes.native('restore-maps');(Q/'maps-after-access-restore.json').write_text(json.dumps(r,indent=2));check('Maps temporary daily access restored',any(b['text']=='WATCH AD TO PLAY TODAY' for b in r['controls']),{'selectedMapId':r.get('selectedMapId')})
print('Downloaded Maps native UI journey complete; daily-access fixture restored.',flush=True)
