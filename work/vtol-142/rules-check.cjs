const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
let limit=0,factories=[],calls=0;
const ctx={selectedPlayer:0,DROID_ANY:99,DROID_TRANSPORTER:9,DROID_SUPERTRANSPORTER:10,VTOL_FACTORY:2,REARM_PAD:3,BUILT:1,
 enumDroid:()=>[],enumStruct:(_p,kind)=>kind===2?factories:[],getStructureLimit:()=>limit,componentAvailable:()=>true,isStructureAvailable:()=>true,
 wtcmd_snapshot:()=>({}),wtcmd_factoryAllows:()=>true,wtcmd_validateDesign:d=>{calls++;return {design:d}},wtcmd_components:{'V-Tol':{propulsionType:'Lift'}},wtcmd_native:{heavy:{value:{Size:2}}}};
vm.createContext(ctx);vm.runInContext(fs.readFileSync('app/src/main/assets/warzone/ui/vtol-native.js','utf8'),ctx);
const checks=[];function check(name,fn){fn();checks.push({name,passed:true});}
check('disabled VTOL production rejects design validation and save even with researched components',()=>{assert.equal(ctx.wtcmd_validateDesign({propulsion:'V-Tol'},true).error,'vtol-disabled');assert.equal(calls,0)});
check('ground design still validates when aircraft are disabled',()=>assert.ok(ctx.wtcmd_validateDesign({propulsion:'wheeled01'},true).design));
check('existing VTOL factory remains usable under a zero new-factory limit',()=>{factories=[{id:1,status:1}];assert.ok(ctx.wtcmd_validateDesign({propulsion:'V-Tol'},true).design)});
check('allowed aircraft can be designed before a factory is completed',()=>{factories=[];limit=5;assert.ok(ctx.wtcmd_validateDesign({propulsion:'V-Tol'},true).design)});
check('heavy aircraft require native factory modules',()=>{assert.equal(ctx.wtcmd_factoryAllows({body:'heavy'},{stattype:2,modules:0}),false);assert.equal(ctx.wtcmd_factoryAllows({body:'heavy'},{stattype:2,modules:2}),true)});
fs.writeFileSync('work/vtol-142/rules-check.json',JSON.stringify({checks,kind:'source harness, not native multiplayer host tests'},null,2));console.log(JSON.stringify(checks));
