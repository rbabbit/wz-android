from qa111 import *
if state()['help']:ui.tap('Close HELP & CONTROLS');wait(lambda s:not s['help'])
menu();tap('#cw-sectors [data-cw=save]')
end=time.time()+25;save=None
while time.time()<end:
 save=e("(()=>{let s=document.getElementById('warzone-game-frame').contentWindow.WarzoneSavedGames.report();return JSON.stringify({busy:s.busy,ready:s.ready,error:s.error,savedId:s.savedId,mode:s.mode});})()")
 if save and not save['busy'] and (save.get('savedId') or save.get('error')):break
 time.sleep(.3)
check('Campaign Save succeeds before final audio build',bool(save and save.get('savedId') and not save.get('error')),save);(Q/'campaign-save-result.json').write_text(json.dumps(save,indent=2));shot('campaign-save-prepared')
print(e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,s=g.__warzoneCommands.report().snapshot;return JSON.stringify({keys:Object.keys(s||{}),trucks:s?.trucks,selected:s?.selectedUnits});})()"),flush=True)
