const fs=require('node:fs'),q=require('./cdp.cjs');
(async()=>{const c=await q.connect();try{
 const visible=sel=>`!!parent.document.querySelector(${JSON.stringify(sel)})`;
 for(const [step,id]of [['body','Body5REC'],['propulsion','HalfTrack'],['0','Flame1Mk1']]){
  await c.tap('[data-step="'+step+'"]');await c.wait(visible('[data-part="'+id+'"]'),5000);await c.tap('[data-part="'+id+'"]');
 }
 await c.wait('!parent.document.querySelector("#wt-save-design").disabled',5000);await c.tap('#wt-save-design');
 await c.wait('__warzoneCommands.report().saved?.some(d=>d.body==="Body5REC"&&d.propulsion==="HalfTrack")',7000);
 await c.evaluate('__warzoneCommands.open("saved");true');
 await c.wait('parent.document.querySelector(".wt-library-row [data-preview-state=ready] img")?.naturalWidth>0',10000);c.screen('mp-saved-real-tank');
 const before=await c.evaluate('({saved:__warzoneCommands.report().saved,previews:WarzoneUnitPreviews.report()})');
 const queued=await c.evaluate(`(async()=>{const p=__warzoneCommands,s=p.report().snapshot,f=s.factories.find(f=>f.kind==='Factory');return p.send('queue-production',{factoryId:f.id,design:{name:'Preview check',body:'Body5REC',propulsion:'HalfTrack',turrets:['Flame1Mk1']},count:5});})()`);
 await c.evaluate('__warzoneCommands.open("queue");true');await c.wait('parent.document.querySelector(".wt-order-production [data-preview-state=ready] img")?.naturalWidth>0',10000);c.screen('mp-orders-real-tank');
 await c.evaluate('__warzoneCommands.open("factory");true');await c.wait(visible('[data-factory-family="vehicle"]'),4000);await c.tap('[data-factory-family="vehicle"]');
 await c.wait('Array.from(parent.document.querySelectorAll("[data-wz-unit-preview]")).some(e=>e.dataset.wzUnitPreview.includes("Body5REC")&&e.dataset.previewState==="ready")',10000);c.screen('mp-manufacturing-real-tank');
 fs.writeFileSync(__dirname+'/ui-journey.json',JSON.stringify({before,queued,after:await c.evaluate('({previews:WarzoneUnitPreviews.report(),history:__warzoneCommands.report().history.slice(-10)})'),errors:c.errors},null,2));
 console.log('Saved-design, native production, Orders and Manufacturing previews visible.');
}finally{c.close()}})().catch(e=>{console.error(e);process.exitCode=1});
