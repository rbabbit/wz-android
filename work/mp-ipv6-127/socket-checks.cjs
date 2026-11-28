// Exercise the shipped loader methods and bridge against real local TCP sockets.
const fs=require('fs'),vm=require('vm'),net=require('net'),assert=require('assert');
const loader=fs.readFileSync('app/src/main/assets/multiplayer/warzone2100.js','utf8');
const bridge=fs.readFileSync('app/src/main/assets/multiplayer/socket-bridge.js','utf8');
const rows=[];function check(name,value){assert(value,name);rows.push({name,passed:true});console.log('PASS '+name);}
class ErrnoError extends Error{constructor(errno){super(String(errno));this.errno=errno;}}
const FS={ErrnoError,createNode:()=>({}),createStream:()=>({fd:17})};
const sockfs={root:{},nextname:()=>'',stream_ops:{},websocket_sock_ops:{}};
const socketBody=loader.match(/createSocket\(family,type,protocol\)(\{[\s\S]*?\}),getSocket\(fd\)/)[1];
const createSocket=Function('FS','SOCKFS','return function(family,type,protocol)'+socketBody)(FS,sockfs);
check('IPv4 socket remains accepted',createSocket(2,1,6).family===2);
check('IPv6 socket accepted',createSocket(10,1,6).family===10);
assert.throws(()=>createSocket(1,1,6),e=>e.errno===5);check('Unrelated address family still rejected',true);
assert.throws(()=>createSocket(2,9,6),e=>e.errno===28);check('Invalid socket type still rejected',true);
const begin=loader.indexOf('createPeer(sock,addr,port){'),end=loader.indexOf(',getPeer(sock,addr,port)',begin);
const peerBody=loader.slice(begin,end).replace('createPeer(sock,addr,port)','function(sock,addr,port)');
async function echoServer(host){const server=net.createServer(s=>s.on('data',d=>s.write(d)));await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(0,host,resolve)});return server;}
async function main(){
 const commands=[],connections=new Map();let c;
 class CloseEvent extends Event{constructor(type,data){super(type);Object.assign(this,data);}}
 class Channel{postMessage(){}close(){}}
 const native={open(id,host,port){commands.push({id,host,port});const s=net.createConnection({host,port});connections.set(id,s);s.on('connect',()=>c.PcSocket.receive(id,'open',''));s.on('data',d=>c.PcSocket.receive(id,'data',d.toString('base64')));s.on('error',e=>c.PcSocket.receive(id,'error',e.message));s.on('close',()=>{connections.delete(id);c.PcSocket.receive(id,'close','');});},send(id,b64){connections.get(id).write(Buffer.from(b64,'base64'));},close(id){connections.get(id)?.destroy();}};
 c={console,URL,EventTarget,Event,MessageEvent,CloseEvent,BroadcastChannel:Channel,AndroidSocketBridge:native,ArrayBuffer,Uint8Array,atob,btoa,DOMException,WebSocket:function(){throw Error('Unexpected browser WebSocket')}};c.window=c;c.top=c;vm.createContext(c);vm.runInContext(bridge,c);
 const sf={websocket_sock_ops:{addPeer(){},handlePeerEvents(){}}};const peer=Function('FS','SOCKFS','WebSocket','ENVIRONMENT_IS_NODE','return ('+peerBody+')')(FS,sf,c.WebSocket,false);
 const v4=await echoServer('127.0.0.1'),v6=await echoServer('::1');
 try{
  for(const [host,server,label] of [['127.0.0.1',v4,'IPv4'],['::1',v6,'IPv6'],['0:0:0:0:0:0:0:1',v6,'expanded IPv6'],['::ffff:127.0.0.1',v4,'IPv4-mapped IPv6'],['localhost',v6,'hostname']]){
   const p=peer({type:1,peers:{}},host,server.address().port);const s=p.socket;
   await new Promise((resolve,reject)=>{const t=setTimeout(()=>reject(Error(label+' open timed out')),4000);s.addEventListener('open',()=>{clearTimeout(t);resolve();},{once:true});s.addEventListener('error',()=>reject(Error(label+' open error')),{once:true});});
   const data=Uint8Array.from({length:1024},(_,i)=>i%256);
   const received=new Promise((resolve,reject)=>{const t=setTimeout(()=>reject(Error(label+' receive timed out')),4000);s.addEventListener('message',e=>{clearTimeout(t);resolve(Buffer.from(e.data));},{once:true});});
   s.send(data);assert.deepEqual(await received,Buffer.from(data));check(label+' binary TCP round-trip',true);
   const last=commands.at(-1);check(label+' bridge host normalized',!last.host.includes('[')&&!last.host.includes(']'));
   if(label==='IPv4')check('IPv4 URL unchanged',s.url===`ws://127.0.0.1:${server.address().port}/`);
   if(label==='IPv6')check('IPv6 URL uses required brackets',s.url===`ws://[::1]:${server.address().port}/`);
   const closed=new Promise(resolve=>s.addEventListener('close',resolve,{once:true}));s.close();await closed;check(label+' close cleans up native socket',!connections.has(s.id));
  }
 }finally{for(const s of connections.values())s.destroy();await Promise.all([v4,v6].map(s=>new Promise(r=>s.close(r))));}
 fs.writeFileSync('work/mp-ipv6-127/socket-checks.json',JSON.stringify({passed:true,checks:rows,fixture:'Node VM executes actual shipped loader methods and bridge against local IPv4/IPv6 TCP echo servers; not an Android or carrier test'},null,2));
}
main().catch(e=>{console.error(e);process.exitCode=1;});
