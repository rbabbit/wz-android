from qa111 import *
ui.tap('LOAD');s=wait(lambda s:s.get('campaign') and s['campaign'].get('worldSafe'),90)
restored=e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,s=g.WarzoneSavedGames.report();return JSON.stringify({ready:s.ready,loading:s.loading,error:s.error,slotId:s.slotId,nativeLevel:g.__warzoneCampaign.report().snapshot.nativeLevel,time:g.__warzoneCampaign.report().snapshot.gameTime});})()")
check('Native Campaign archive load restored',restored.get('ready') and not restored.get('error') and restored.get('slotId')==json.loads((Q/'campaign-save-result.json').read_text())['savedId'],restored);(Q/'campaign-load-result.json').write_text(json.dumps(restored,indent=2));shot('delivery-restored-campaign')
main=mainwheel();menu_s=menu();check('Final APK wheel swap same footprint',main['wheelRect']==menu_s['wheelRect'] and len(menu_s['sectors'])==5)
tap('#cw-centre');wait(lambda s:s['wheel']['open'] and not s['wheel']['menu']);menu();ui.back();wait(lambda s:s['wheel']['open'] and not s['wheel']['menu']);check('Final APK X and Back restore normal wheel',True)
# First normal mission has no HQ; existing native production/research gates stay authoritative.
for key in ['factory','research','build']:
 mainwheel();tap('#cw-sectors [data-cw='+key+']')
 if key=='factory':wait(lambda s:s['panels']['page']=='factory');selector='#wt-command-pages .cw-panelclose'
 elif key=='research':wait(lambda s:s['research']);selector='#blocknight-research-shell .cw-panelclose'
 else:wait(lambda s:s['panels']['buildOpen']);selector='#wt-build-sidebar .cw-panelclose'
 check('Main '+key+' opens existing control',True);shot('delivery-'+key)
 tap(selector);wait(lambda s:not s['panels']['page'] and not s['panels']['buildOpen'] and not s['research'])
mainwheel();tap('#cw-sectors [data-cw=units]');check('Units drawer opens',state()['wheel']['units']);shot('delivery-units');ui.back();wait(lambda s:not s['wheel']['open'] and not s['wheel']['units'])
print('SELECTION DATA',e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({commands:g.__warzoneCommands.report().snapshot?.trucks,combat:g.__kalaWarzoneTouch.report().combatLockState,terrain:g.WarzoneTerrain.report()});})()"),flush=True)
