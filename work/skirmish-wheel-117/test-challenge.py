from test117 import *
if routes.native()['challengeSetup'] is None:
 route_tap('‹ BACK');routes.wait(lambda s:s['mapsSetup'] is None and s['ffaSetup'] is not None)
 route_tap('CHALLENGE');routes.wait(lambda s:s['challengeSetup'] is not None)
route_tap('PLAY CHALLENGE')
s=ready();check('Challenge retains its own bot and mode rules',s['ffa']['mode']=='challenge' and s['ffa']['botType']=='dumbot25a' and s['ffa']['vtol'] and s['ffa']['players']==2,s['ffa'])
journey('challenge',True);leave_battle('challengeSetup')
print('Challenge native UI journey and normal return complete.',flush=True)
