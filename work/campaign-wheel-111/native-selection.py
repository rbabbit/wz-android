from qa111 import *
mainwheel();tap('#cw-sectors [data-cw=combat]')
end=time.time()+12;data=None
while time.time()<end:
 data=e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({lock:g.__kalaWarzoneTouch.report().combatLockState,selected:g.__warzoneCommands.report().snapshot?.selectedUnits});})()")
 if data['lock']['enabled'] and len(data['lock']['selectedIds'])==len(data['lock']['commandableIds']):break
 time.sleep(.2)
check('All Combat reaches native combat IDs',bool(data and data['lock']['enabled'] and set(data['lock']['selectedIds'])==set(data['lock']['commandableIds'])),data)
mainwheel();tap('#cw-sectors [data-cw=combat]');check('All Combat toggle OFF',e("document.getElementById('warzone-game-frame').contentWindow.__kalaWarzoneTouch.report().combatLockRequested")==False)
e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;g.WarzoneTerrain.active(true);return true;})()")
time.sleep(.3)
selected=e("JSON.stringify(document.getElementById('warzone-game-frame').contentWindow.__warzoneCommands.report().snapshot.selectedUnits)");print('SELECTED',selected,flush=True)
(Q/'native-selection.json').write_text(json.dumps(data,indent=2))
