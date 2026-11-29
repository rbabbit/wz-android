const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync('app/src/main/assets/warzone/ui/vtol-native.js','utf8');
let limit=5;
const ctx={selectedPlayer:0,DROID_ANY:99,DROID_TRANSPORTER:9,DROID_SUPERTRANSPORTER:10,VTOL_FACTORY:2,REARM_PAD:3,BUILT:1,
 enumDroid:()=>[{id:1,player:0,isVTOL:true,droidType:1},{id:2,player:1,isVTOL:true,droidType:1},{id:3,player:0,isVTOL:true,droidType:9},{id:4,player:0,isVTOL:false,droidType:1}],
 enumStruct:()=>[],getStructureLimit:()=>limit,componentAvailable:()=>true,isStructureAvailable:()=>true,
 wtcmd_snapshot:()=>({power:100}),wtcmd_factoryAllows:()=>true,wtcmd_native:{heavy:{value:{Size:2}}}};
vm.createContext(ctx);vm.runInContext(source,ctx);
const checks=[];function check(name,f){f();checks.push({name,passed:true});}
check('capability data excludes enemy units and transporters',()=>assert.deepEqual(Array.from(ctx.wtcmd_snapshot().vtol.aircraft,d=>d.id),[1]));
check('existing player aircraft are retained when production is prohibited',()=>{limit=0;assert.equal(ctx.wtcmd_snapshot().vtol.aircraft.length,1);assert.equal(ctx.wtcmd_snapshot().vtol.factoryLimit,0);});
check('heavy aircraft require factory modules',()=>{assert.equal(ctx.wtcmd_factoryAllows({body:'heavy'},{stattype:2,modules:0}),false);assert.equal(ctx.wtcmd_factoryAllows({body:'heavy'},{stattype:2,modules:2}),true);});
check('native helper uses no unavailable flight mutation APIs',()=>assert.equal(/\borderDroid(?:Loc|Obj)?\s*\(/.test(source),false));
fs.writeFileSync('work/vtol-141/capability-checks.json',JSON.stringify({checks,actualGameplay:false},null,2));console.log(JSON.stringify(checks));
