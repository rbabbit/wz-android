(()=>{
 const m=LaunchedModule||Module,fs=m.FS,player=__warzoneCommands.report().snapshot.player;
 window.__buildArtAudit={done:false,rows:[],before:JSON.stringify(__warzoneCommands.report().snapshot.jobs)};
 fetch('/warzone/command-catalog.json').then(r=>r.json()).then(async catalog=>{
  for(const item of catalog.buildings){
   const nonce='build-art-'+Date.now()+'-'+item.id,key='audit:'+item.id,request={nonce,key,player,design:{structure:item.id}};
   fs.writeFile('/tmp/wz-unit-preview-request.json',JSON.stringify(request));
   let reply=null,end=performance.now()+5000;
   while(performance.now()<end){try{const r=JSON.parse(fs.readFile('/tmp/wz-unit-preview-result.json',{encoding:'utf8'}));if(r.nonce===nonce){reply=r;break;}}catch{}await new Promise(r=>setTimeout(r,60));}
   __buildArtAudit.rows.push({id:item.id,name:item.name,reply:reply||{ok:false,reason:'timeout'}});
  }
  __buildArtAudit.done=true;__buildArtAudit.after=JSON.stringify(__warzoneCommands.report().snapshot.jobs);
 });return true;
})()