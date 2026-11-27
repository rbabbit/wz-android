from qa111 import *
labels=ui.labels();print([x for x in labels if any(w in (x[0]+' '+x[1]).lower() for w in ['find','search'])],flush=True)
ui.tap('Find a weapon, upgrade or answer…',True);ui.adb('shell','input','text','build');shot('delivery-help-keyboard');ui.back();check('Keyboard Back keeps Help open',state()['help']);ui.back();wait(lambda s:not s['help']);check('Help Back restores input',not state()['input'])
menu();tap('#cw-sectors [data-cw=save]')
end=time.time()+25;save=None
while time.time()<end:
 save=e("(()=>{let s=document.getElementById('warzone-game-frame').contentWindow.WarzoneSavedGames.report();return JSON.stringify({busy:s.busy,ready:s.ready,error:s.error,savedId:s.savedId,mode:s.mode});})()")
 if save and not save['busy'] and (save.get('savedId') or save.get('error')):break
 time.sleep(.3)
check('Campaign Save succeeds',bool(save and save.get('savedId') and not save.get('error')),save);(Q/'campaign-save-result.json').write_text(json.dumps(save,indent=2));shot('delivery-save-success')
print('COMMAND SNAPSHOT',e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,s=g.__warzoneCommands.report().snapshot;return JSON.stringify({keys:Object.keys(s||{}),trucks:s?.trucks,selected:s?.selectedUnits});})()"),flush=True)
