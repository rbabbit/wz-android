const fs=require('fs'),vm=require('vm'),assert=require('assert');
const source=fs.readFileSync('app/src/main/assets/warzone/quick-towers.js','utf8');
const block=source.slice(source.indexOf('  function checkpoint()'),source.indexOf('  function commandWheelControls()'));
async function run(failSync=false,badIdentity=false){
 const data=new Map(),values={},messages=[];let stamp=1;
 const native={stat:()=>({mtime:stamp}),readFile:p=>{if(p.endsWith('/gam.json'))return JSON.stringify({gameTime:1000,levelName:'Sk-Rush'});if(p.endsWith('/scriptstate.json'))return JSON.stringify({rules:{quickTowerState:{wave:3},quickTowersSession:badIdentity?'wrong':'test'}});throw Error('bad path')},syncfs:(_a,cb)=>cb(failSync?Error('disk full'):null)};
 const context={setTimeout,clearTimeout,Date,Promise,JSON,Object,Error,localStorage:{getItem:k=>values[k],setItem:(k,v)=>values[k]=v},window:{LaunchedModule:{FS:native,WZVAL_configDirPath:'/config'},__kalaWarzoneTouch:{nativePressKey:()=>{stamp++;return true;}},BlockNightAndroid:{showNotice:m=>messages.push(m)}},updateHud:m=>messages.push(m)};
 vm.createContext(context);vm.runInContext("let saving=false,snapshot={phase:'build',gameTime:1000,wave:3},scenario={level:1},session='test',checkpointKey='checkpoint';"+block+';globalThis.save=saveCheckpoint;globalThis.isSaving=()=>saving;',context);
 const ok=await context.save();assert.strictEqual(ok,!failSync&&!badIdentity);assert.strictEqual(context.isSaving(),false);
 assert.strictEqual(Boolean(values.checkpoint),ok);if(ok)assert.strictEqual(JSON.parse(values.checkpoint).wave,3);
 return {case:badIdentity?'Wrong native session rejected':failSync?'Storage failure does not claim saved':'Native checkpoint + storage completion required',passed:true};
}
(async()=>{const results=[];for(const flags of [[false,false],[true,false],[false,true]])results.push(await run(...flags));
 const rules=fs.readFileSync('app/src/main/assets/warzone/quick-towers-rules.js','utf8').split('// A native QuickSave')[1];const st={wave:5,placed:{Tower:2},prepUntil:12000,lastNonce:'old',lastEmitAt:9000,mapView:true};
 const c={quickTowerState:st,quickTowersSession:'old',includeJSON:()=>({session:'new'}),hideInterface(){},setMiniMap(v){this.map=v},quickTowersEmit(){}};vm.createContext(c);vm.runInContext('// A native QuickSave'+rules+';quickTowers_eventGameLoaded();',c);assert.strictEqual(c.quickTowersSession,'new');assert.strictEqual(st.wave,5);assert.strictEqual(st.placed.Tower,2);assert.strictEqual(st.prepUntil,12000);results.push({case:'Load handler preserves quotas, wave and timer; refreshes session',passed:true});fs.writeFileSync('work/quick-menu-108/save-component-results.json',JSON.stringify({fixture:'Mock filesystem and input; not a native-engine save/load test',results},null,2));console.log(JSON.stringify(results));})().catch(e=>{console.error(e);process.exit(1)});
