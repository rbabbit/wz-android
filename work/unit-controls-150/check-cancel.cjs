const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync('app/src/main/assets/warzone/ui/unit-controls-native.js','utf8');
const runtime=fs.readFileSync('app/src/main/assets/multiplayer/mobile-ui-runtime.js','utf8');
const parts=runtime.slice(runtime.indexOf('function wtcmd_templateParts('),runtime.indexOf('function wtcmd_templateAvailable('));
const A={name:'Tank',body:'Body1',propulsion:'tracked01',turrets:['Gun']},B={name:'Borg',body:'CyborgLightBody',propulsion:'CyborgLegs',turrets:['CyborgCannon']};
const key=d=>JSON.stringify([d.body,d.propulsion,d.turrets]);
function fixture(failed=false){
 const factories=[{id:1,player:0,status:1,stattype:1},{id:2,player:0,status:1,stattype:2}];
 const c={selectedPlayer:0,BUILT:1,FACTORY:1,CYBORG_FACTORY:2,VTOL_FACTORY:3,wtcmd_production:{'1':[{id:'a',design:A},{id:'b',design:B}],'2':[{id:'c',design:A}]},wtcmd_factoryActive:{'1':{id:'active',design:A}},wtcmd_productionRepeats:{'1':{design:A},'2':{design:B}},enumStruct:()=>factories,wtcmd_currentProduction:f=>f.id===1?A:null,structureIdle:f=>f.id!==1,wtcmd_templateParts:d=>d,wtcmd_productionDesignKey:key,wtcmd_productionObservation:f=>({queueKnown:true,progress:{available:true,currentId:f.id+':11:12'}}),towersCancelProduction:()=>!failed,wtcmd_setProductionRepeatPlan:(f)=>delete c.wtcmd_productionRepeats[f.id],wtcmd_answer:(command,ok,reason,result)=>c.reply={ok,reason,result}};
 vm.createContext(c);vm.runInContext(parts+'\n'+source,c);return c;
}
let c=fixture();c.wtuc_cancelProduction({action:'cancel-recipe-production',recipeKey:key(A)});assert(c.reply.ok);assert.equal(c.wtcmd_production[1].length,1);assert.equal(c.wtcmd_production[1][0].id,'b');assert.equal(c.wtcmd_production[2].length,0);assert(!c.wtcmd_factoryActive[1]);assert(!c.wtcmd_productionRepeats[1]);assert(c.wtcmd_productionRepeats[2]);
c=fixture();c.wtuc_cancelProduction({action:'cancel-all-production'});assert(c.reply.ok);assert(Object.values(c.wtcmd_production).every(q=>q.length===0));assert.equal(Object.keys(c.wtcmd_productionRepeats).length,0);
c=fixture(true);c.wtuc_cancelProduction({action:'cancel-recipe-production',recipeKey:key(A)});assert(!c.reply.ok);assert.equal(c.wtcmd_production[1].length,2);assert(c.wtcmd_factoryActive[1]);assert(c.wtcmd_productionRepeats[1]);
console.log('Actual cancellation extension passed: matching design across factories, unrelated queue/repeat preserved, global cancel, native cancellation rejection retains that factory.');
