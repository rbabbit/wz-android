const fs=require('fs'),vm=require('vm'),assert=require('assert');
const calls=[],canceled=[];
const context=vm.createContext({URL,EventTarget,Event,DOMException,TextEncoder,TextDecoder,Uint8Array,ArrayBuffer,
 Response,Request,Headers,fetch,btoa,atob,setTimeout,clearTimeout,console,
 location:{href:'https://appassets.androidplatform.net/assets/multiplayer/index.html'},
 XMLHttpRequest:class extends EventTarget{},BroadcastChannel:class{postMessage(){}},
 AndroidLobbyHttp:{request(...args){calls.push({family:0,args});},requestFamily(...args){calls.push({family:args[5],args});},cancel(id){canceled.push(id);}}});
vm.runInContext('window=globalThis;window.top=window;',context);
vm.runInContext(fs.readFileSync('app/src/main/assets/multiplayer/lobby-http.js','utf8'),context);
function send(hint,method='POST',path='/lobby/api/v1/game/test/request-join'){
 context.hint=hint;context.method=method;context.path=path;
 vm.runInContext(`var x=new XMLHttpRequest();x.open(method,'https://wzlobby.wz2100.net'+path);x.setRequestHeader('Content-Type','application/json');if(hint!==null)x.setRequestHeader('X-WZ-Android-Join-Family',hint);x.send('{}');`,context);
 return calls.at(-1);
}
assert.equal(send(null).family,0);
for(const family of [4,6]){
 const call=send(String(family));assert.equal(call.family,family);
 assert(!Object.keys(JSON.parse(call.args[3])).some(x=>x.toLowerCase()==='x-wz-android-join-family'));
}
for(const hint of ['ipv4','7','4, 6',''])assert.equal(send(hint).family,0);
assert.equal(send('4','GET').family,0);assert.equal(send('4','POST','/api/v1/games').family,0);
const count=calls.length;
vm.runInContext('PcLobbyHttp.cancelFamily()',context);
assert.equal(canceled.length,2);
for(const call of calls.filter(x=>x.family)){
 context.id=call.args[0];assert.equal(vm.runInContext("PcLobbyHttp.receive(id,200,'{}',btoa('{}'),'')",context),false);
}
assert.equal(calls.length,count,'Cancellation must not replay a request');
const normal=calls.find(x=>!x.family);context.id=normal.args[0];
assert.equal(vm.runInContext("PcLobbyHttp.receive(id,200,'{}',btoa('{}'),'')",context),true);
assert.equal(vm.runInContext("PcLobbyHttp.receive(id,200,'{}',btoa('{}'),'')",context),false);
console.log('PASS bridge primary/family isolation, private metadata removal, invalid-hint handling, cancellation and duplicate delivery');
