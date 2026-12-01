const fs=require('node:fs'),q=require('./cdp.cjs');
(async()=>{const c=await q.connect();try{
 const action=process.argv[2];let value;
 if(action==='ready'){process.env.WZ_QA_UI_INPUT='trusted-cdp';await c.tap('#mp-room-ready');value=true;}
 else if(action==='prepare')value=await c.evaluate(`(async()=>{
   const p=__warzoneCommands,s=p.report().snapshot,cf=s.factories.find(f=>/Cyborg/.test(f.kind)),vf=s.factories.find(f=>f.kind==='Factory');
   return await Promise.all([p.send('queue-production',{factoryId:cf.id,templateId:'Cyb-Cannon-GROUND',count:1}),
    p.send('queue-production',{factoryId:vf.id,design:{name:'Controls tank',body:'Body1REC',propulsion:'tracked01',turrets:['MG1Mk1']},count:1})]);})()`);
 else if(action==='state')value=await c.evaluate(`({selected:__warzoneCommands.report().snapshot.selectedUnits,factories:__warzoneCommands.report().snapshot.factories.filter(f=>f.active||f.queue.length||f.repeat?.enabled).map(f=>({id:f.id,active:f.active,queue:f.queue,repeat:f.repeat})),group:WarzoneUnitSelection.report()})`);
 else if(action==='groups'){
   await c.evaluate('__warzoneCommands.close();true');await c.paint();
   value={};
   for(const kind of ['tanks','borgs']){
    await c.tap('[data-unit-group="'+kind+'"]');
    await c.wait('!WarzoneUnitSelection.report().busy',4000);
    value[kind]=await c.evaluate('({selection:WarzoneUnitSelection.report(),selected:__warzoneCommands.report().snapshot.selectedUnits,native:PcMultiplayerNative.state.combatLock})');
   }
   c.screen('mp-group-selection');
 }else if(action==='cancel-setup')value=await c.evaluate(`(async()=>{
  const p=__warzoneCommands,s=p.report().snapshot,cf=s.factories.filter(f=>/Cyborg/.test(f.kind));
  return await Promise.all([p.send('queue-production',{factoryId:cf[0].id,templateId:'Cyb-Cannon-GROUND',count:10,repeat:true}),
   p.send('queue-production',{factoryId:cf[1].id,templateId:'Cyb-Cannon-GROUND',count:10,repeat:true}),
   p.send('queue-production',{factoryId:cf[2].id,templateId:'Cyb-Flamer-GROUND',count:10,repeat:true})]);})()`);
 else if(action==='cancel-recipe'){
  await c.evaluate('__warzoneCommands.open("factory");true');await c.paint();
  await c.tap('[data-produce-template="Cyb-Cannon-GROUND"]');
  // The preceding normal manufacture tap also proves the row remains usable.
  const selector='.wt-factory-design-row:has([data-produce-template="Cyb-Cannon-GROUND"]) .wt-factory-cancel-recipe';
  await c.tap(selector);await c.wait('__warzoneCommands.report().history.some(r=>r.action==="cancel-recipe-production")',5000);
  await c.evaluate('__warzoneCommands.send("state",{}, {fresh:true})');
  value=await c.evaluate('({history:__warzoneCommands.report().history.slice(-3),factories:__warzoneCommands.report().snapshot.factories.filter(f=>f.active||f.queue.length||f.repeat?.enabled).map(f=>({id:f.id,active:f.active?.design?.turrets,current:f.currentProduction?.turrets,queue:f.queue.map(j=>j.design.turrets),repeat:f.repeat}))})');
  c.screen('mp-cancel-recipe');
 }else if(action==='cancel-all'){
  await c.tap('[data-action="cancel-all-production"]');await c.wait('__warzoneCommands.report().history.some(r=>r.action==="cancel-all-production")',5000);
  await c.evaluate('__warzoneCommands.send("state",{}, {fresh:true})');
  value=await c.evaluate('({history:__warzoneCommands.report().history.slice(-3),factories:__warzoneCommands.report().snapshot.factories.filter(f=>f.active||f.currentProduction||f.queue.length||f.repeat?.enabled).map(f=>({id:f.id,active:f.active?.design?.turrets,current:f.currentProduction?.turrets,waiting:f.queue.length,repeat:f.repeat}))})');
  c.screen('mp-cancel-all');
 }
 fs.writeFileSync(__dirname+'/'+action+'.json',JSON.stringify(value,null,2));console.log(JSON.stringify(value));
}finally{c.close();}})().catch(e=>{console.error(e);process.exitCode=1});
