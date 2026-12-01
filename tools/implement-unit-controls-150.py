from pathlib import Path
R=Path(__file__).resolve().parents[1];Q=R/'work/unit-controls-150'
def edit(name,changes):
 p=R/name;s=p.read_text()
 for a,b in changes:
  if s.count(a)!=1:raise RuntimeError('Unexpected anchor '+name+': '+a[:90])
  s=s.replace(a,b,1)
 backup=Q/'before'/name;backup.parent.mkdir(parents=True,exist_ok=True)
 if not backup.exists():backup.write_bytes(p.read_bytes())
 p.write_text(s,encoding='utf-8',newline='\n')
edit('app/src/main/java/com/rbabbit/blocknight/warzone/MultiplayerActivity.java',[
 ('path.startsWith("ui/") || path.startsWith("research-icons/") || path.startsWith("build-icons/")','path.startsWith("ui/") || path.startsWith("research-icons/") || path.startsWith("build-icons/") || path.startsWith("unit-icons/")')])
edit('app/src/main/java/com/rbabbit/blocknight/warzone/UnitVisualSettings.java', [('getInt("unit_visual_scale", 3)','getInt("unit_visual_scale", 2)')])
edit('app/src/main/assets/warzone/ui/language.js',[('let unitScale=3;','let unitScale=2;')])
edit('app/src/main/assets/warzone/ui/vtol-controls.js',[
 ("const ready = fetch('/warzone/ui/vtol-native.js').then(r => {", "const ready = Promise.all(['/warzone/ui/vtol-native.js','/warzone/ui/unit-controls-native.js'].map(path=>fetch(path).then(r => {"),
 ("}).then(source => { nativeSource = source; });", "}))).then(sources => { nativeSource = sources.join('\\n'); });"),
 ("return source + '\\n' + marker + '\\n' + nativeSource;", "return source.replace(anchor,anchor+'\\n            else if (command.action === \\\"cancel-recipe-production\\\" || command.action === \\\"cancel-all-production\\\") wtuc_cancelProduction(command);') + '\\n' + marker + '\\n' + nativeSource;")])
for p in (R/'app/src/main/assets').rglob('*.html'):
 if 'vtol-controls.js' in p.read_text():
  # This is an existing shared game entry point, not a new launcher.
  edit(p.relative_to(R).as_posix(),[('<script src="/warzone/ui/vtol-controls.js"></script>','<script src="/warzone/ui/vtol-controls.js"></script><script src="/warzone/ui/unit-selection.js"></script>')])
edit('app/src/main/assets/warzone-touch-controls.js',[
 ("current.action!=='select-visible-trucks'", "!['select-visible-trucks','select-combat-tanks','select-combat-borgs'].includes(current.action)"),
 ("action:'select-visible-trucks', context, activation, combatIntentNonce:ack.requestNonce", "action:options.combatKind?'select-combat-'+options.combatKind:'select-visible-trucks', context, activation, combatIntentNonce:ack.requestNonce"),
 ('selectAllUnits, selectAllVtols,', "selectAllUnits, selectAllVtols,\n    selectCombatGroup:kind=>{if(!['tanks','borgs'].includes(kind))return Promise.resolve({ok:false});releaseAll(true);resetCombatMode();return nativeSelectVisibleTrucks({combatKind:kind});},")])
edit('app/src/main/assets/multiplayer/mobile-controls.js',[
 ("native.command('select-visible-trucks',{},dispatchCurrent", "native.command(options.combatKind?'select-combat-'+options.combatKind:'select-visible-trucks',{},dispatchCurrent"),
 ("selectAllCombat:()=>command('combat'),", "selectCombatGroup:kind=>{if(!['tanks','borgs'].includes(kind))return Promise.resolve({ok:false});releaseAll();resetCombatMode();return nativeSelectVisibleTrucks({combatKind:kind});},\n    selectAllCombat:()=>command('combat'),")])
edit('app/src/main/assets/multiplayer/native-ui-adapter.js',[
 ("['select-visible-trucks','stop-selected'].includes(action)", "['select-visible-trucks','select-combat-tanks','select-combat-borgs','stop-selected'].includes(action)")])
P='app/src/main/assets/warzone-command-pages.js'
edit(P,[
 ("CyborgFlamer01:'Flamer.gif',CyborgSpade:'Engineering.gif'", "CyborgFlamer01:'Flamer.gif',CyborgSpade:'Engineering.gif','Cyb-Wpn-Grenade':'Mortar.gif',CyborgRepair:'Mobile Repair Turret.gif'"),
 ("${button('•••',`id=\"wt-factory-menu-toggle\"", "${button('CANCEL ALL','data-action=\"cancel-all-production\" aria-label=\"Cancel all manufacturing at every factory\"','wt-factory-cancel-all')}${button('•••',`id=\"wt-factory-menu-toggle\""),
 ('function repeatControl(recipe,factory){', '''function recipeHasOrders(recipe){
    return state.snapshot.factories.some(f=>[f.active?.design,f.currentProduction,f.repeat?.enabled?f.repeat.design:null,...(f.queue||[]).map(j=>j.design)].some(d=>d&&templateParts(d)===recipe.key));
  }
  function cancelRecipeControl(recipe){
    const busy=state.productionCancellations.size>0||state.productionRequests.size>0;
    return button('C',`data-cancel-recipe="${esc(recipe.key)}" aria-label="Cancel all manufacturing of ${esc(recipe.name)}" title="Cancel this design at every factory"${busy||!recipeHasOrders(recipe)?' disabled':''}`,'wt-factory-cancel-recipe');
  }
  async function cancelManufacturing(recipeKey=null){
    if(state.productionCancellations.size||state.productionRequests.size)return;
    const epoch=state.manufacturingEpoch,token={epoch},factories=(state.snapshot?.factories||[]).filter(f=>f.ready);
    for(const f of factories)state.productionCancellations.set(f.id,token);
    refreshLive();
    try{
      const reply=await send(recipeKey?'cancel-recipe-production':'cancel-all-production',recipeKey?{recipeKey}:{});
      if(epoch!==state.manufacturingEpoch)return;
      for(const f of reply.result?.factories||[])if(f.ok){
        for(const key of state.productionRepeatDrafts.keys())if(key.startsWith(`${f.factoryId}:`)&&(!recipeKey||key===repeatDraftKey(f.factoryId,recipeKey)))state.productionRepeatDrafts.delete(key);
      }
      if(!reply.ok)notify(reason(reply.reason));
    }finally{
      for(const f of factories)if(state.productionCancellations.get(f.id)===token)state.productionCancellations.delete(f.id);
      requestState();refreshLive();
    }
  }
  function repeatControl(recipe,factory){'''),
 ('${repeatControl(recipe,factory)}${allProductionControl(recipe,factory)}', '${cancelRecipeControl(recipe)}${repeatControl(recipe,factory)}${allProductionControl(recipe,factory)}'),
 ("const repeat=row.querySelector('.wt-factory-repeat'),on=repeatForRecipe(factory,recipe);", "const cancel=row.querySelector('.wt-factory-cancel-recipe');if(cancel)cancel.disabled=state.productionCancellations.size>0||state.productionRequests.size>0||!recipeHasOrders(recipe);\n      const repeat=row.querySelector('.wt-factory-repeat'),on=repeatForRecipe(factory,recipe);"),
 ('    updateProductionFeedback();\n  }\n  function toggleProductionRepeat', "    const cancelAll=content?.querySelector('.wt-factory-cancel-all');if(cancelAll)cancelAll.disabled=state.productionCancellations.size>0||state.productionRequests.size>0;\n    updateProductionFeedback();\n  }\n  function toggleProductionRepeat"),
 ('else if(d.productionCancelFactory)cancelProductionOrder(b);', "else if(d.cancelRecipe)void cancelManufacturing(d.cancelRecipe);\n    else if(d.action==='cancel-all-production')void cancelManufacturing();\n    else if(d.productionCancelFactory)cancelProductionOrder(b);")])
edit('app/build.gradle.kts', [('versionCode = 95000258','versionCode = 95000259'),('0.99.149-campaign-mp-test','0.99.150-unit-controls-test')])
print('Shared unit artwork, cancellation and group controls implemented.')
