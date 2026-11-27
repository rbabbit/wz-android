from qa111 import *
print(ui.labels()[-7:],flush=True)
print(e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({host:!!document.querySelector('#blocknight-research-shell'),frame:!!g.document.querySelector('#blocknight-research-shell'),tech:g.__blockNightResearch.report()});})()"),flush=True)
ui.back();print(state()['research'],flush=True)
mainwheel();tap('#cw-sectors [data-cw=build]');wait(lambda s:s['panels']['buildOpen']);shot('delivery-build');check('Main build opens existing control',True)
ui.back();wait(lambda s:not s['panels']['buildOpen']);mainwheel();tap('#cw-sectors [data-cw=units]');check('Units drawer opens',state()['wheel']['units']);shot('delivery-units');ui.back()
print('SELECTION DATA',e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({commands:g.__warzoneCommands.report().snapshot?.trucks,combat:g.__kalaWarzoneTouch.report().combatLockState,terrain:g.WarzoneTerrain.report()});})()"),flush=True)
