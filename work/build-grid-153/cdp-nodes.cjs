const fs=require('node:fs');
(async()=>{
 const targets=await(await fetch('http://127.0.0.1:9243/json')).json();fs.writeFileSync('work/build-grid-153/cdp-targets.json',JSON.stringify(targets,null,2));
 const target=targets.find(t=>t.url.includes('/multiplayer/index.html'))||targets.find(t=>t.type==='page');if(!target)throw Error('No WebView target');
 const ws=new WebSocket(target.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});let serial=0,tree=null;const pending=new Map();
 ws.onmessage=event=>{const m=JSON.parse(event.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);m.error?p.reject(Error(JSON.stringify(m.error))):p.resolve(m.result)}else if(m.method==='LayerTree.layerTreeDidChange')tree=m.params;};
 const call=(method,params={})=>new Promise((resolve,reject)=>{const id=++serial;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});
 await call('Page.enable');await call('Runtime.enable');await call('LayerTree.enable');
 const nodes=[];for(const backendNodeId of [55,56,57,38,80,153]){try{nodes.push(await call('DOM.describeNode',{backendNodeId,depth:0}));}catch(e){nodes.push({id:backendNodeId,error:String(e)})}}fs.writeFileSync('work/build-grid-153/cdp-node-map.json',JSON.stringify(nodes,null,2));console.log(JSON.stringify(nodes.map(n=>n.node?{name:n.node.nodeName,attrs:n.node.attributes,frame:n.node.frameId}:n)));ws.close();
})().catch(e=>{console.error(e);process.exit(1)});
