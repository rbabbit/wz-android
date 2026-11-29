const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const document={addEventListener(){},head:{},body:null};
const window={document,addEventListener(){}};window.parent=window;
const context={window,document,fetch:async()=>({ok:true,text:async()=>''}),setInterval:()=>1,clearInterval(){},performance:{now:()=>0},Set,Promise};
vm.createContext(context);vm.runInContext(fs.readFileSync('app/src/main/assets/warzone/ui/vtol-controls.js','utf8'),context);
const checks=[];
for(const file of ['index.html','index-campaign.html','index-ffa.html','index-challenge.html','index-duel.html','index-survival.html']){
 const text=fs.readFileSync('app/src/main/assets/warzone/'+file,'utf8');
 const match=text.match(/monitorRunDependencies:\s*(function\s*\(left\)\s*\{[^]*?\n\s*\})/);assert.ok(match,file);
 const callback=vm.runInNewContext('('+match[1]+')',{window:{}});let called=0;
 const module={FS:{analyzePath:()=>({exists:false})},preRun:[],totalDependencies:0,setStatus(value){assert.equal(this,module);called++;},monitorRunDependencies:callback};
 window.WarzoneVtolControls.prepare(module);module.monitorRunDependencies(3);module.monitorRunDependencies(0);
 assert.equal(called,2);assert.equal(module.totalDependencies,3);checks.push({name:file+' original loading callback',passed:true});
}
let received;
const probeModule={FS:{analyzePath:()=>({exists:false})},preRun:[],monitorRunDependencies(...args){received={receiver:this,args};return 'monitor-result';},onRuntimeInitialized(...args){received={receiver:this,args};return 'ready-result';}};
window.WarzoneVtolControls.prepare(probeModule);assert.equal(probeModule.monitorRunDependencies(2,'extra'),'monitor-result');assert.equal(received.receiver,probeModule);assert.deepEqual(received.args,[2,'extra']);assert.equal(probeModule.onRuntimeInitialized('ready'),'ready-result');assert.equal(received.receiver,probeModule);assert.deepEqual(received.args,['ready']);
checks.push({name:'Callback receiver, arguments and return values are preserved',passed:true});
fs.writeFileSync('work/startup-143/callback-check.json',JSON.stringify({checks,kind:'source callback regression, not gameplay'},null,2));console.log(JSON.stringify(checks));
