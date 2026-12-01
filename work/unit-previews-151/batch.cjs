const fs=require('node:fs'),q=require('./cdp.cjs');
(async()=>{const c=await q.connect();try{
 const catalog=JSON.parse(fs.readFileSync(q.root+'/app/src/main/assets/warzone/command-catalog.json','utf8')).components;
 const templates=await c.evaluate('__warzoneCommands.report().snapshot.templates');
 const descriptor=d=>({body:d.body,propulsion:d.propulsion,turrets:d.turrets?.length?d.turrets:d.brain&&!/null/i.test(d.brain)?[d.brain]:d.weapons?.length?d.weapons:[d.construct,d.repair,d.ecm,d.sensor].filter(s=>s&&!/null/i.test(s)&&s!=='AutoRepair').slice(0,1)});
 const cases=templates.map(d=>({name:d.fullname,design:descriptor(d)}));
 for(const b of catalog.Body)for(const p of catalog.Propulsion)cases.push({name:b.name+' / '+p.name,design:{body:b.id,propulsion:p.id,turrets:['MG1Mk1']}});
 for(const group of ['Weapon','Construct','Repair','Brain','Sensor','ECM'])for(const t of catalog[group]||[])cases.push({name:group+' '+t.name,design:{body:'Body14SUP',propulsion:'tracked01',turrets:[t.id]}});
 cases.push({name:'Double turret',design:{body:'Body14SUP',propulsion:'tracked01',turrets:['Cannon1Mk1','MG1Mk1']}},{name:'Triple turret',design:{body:'x2_2_Body14SUP',propulsion:'hover01',turrets:['MG1Mk1','Cannon1Mk1','Flame1Mk1']}},{name:'Missing mod component',expectedFailure:true,design:{body:'NotARealBody',propulsion:'tracked01',turrets:['MG1Mk1']}});
 fs.writeFileSync(__dirname+'/cases.json',JSON.stringify(cases,null,2));
 await c.evaluate('__warzoneCommands.close();true');await q.delay(1200);
 const before=await c.evaluate('({templates:__warzoneCommands.report().snapshot.templates,factories:__warzoneCommands.report().snapshot.factories})');
 const results=await c.evaluate(`(async()=>{const cases=${JSON.stringify(cases)},results=[],m=window.LaunchedModule||window.Module,f=m.FS,player=__warzoneCommands.report().snapshot.player;for(let i=0;i<cases.length;i++){const test=cases[i],nonce='audit-'+Date.now()+'-'+i,key=JSON.stringify(test.design);f.writeFile('/tmp/wz-unit-preview-request.json',JSON.stringify({nonce,key,player,design:test.design}));let reply;const end=performance.now()+10000;while(performance.now()<end){try{reply=JSON.parse(f.readFile('/tmp/wz-unit-preview-result.json',{encoding:'utf8'}));}catch{}if(reply?.nonce===nonce)break;await new Promise(r=>setTimeout(r,60));}if(reply?.nonce!==nonce)throw Error('Timed out '+test.name);const row={...test,native:reply};if(reply.ok){const data=f.readFile('/tmp/wz-unit-preview-result.rgba');let str='';for(const v of data)str+=String.fromCharCode(v);row.pixels=btoa(str);}results.push(row);}try{f.unlink('/tmp/wz-unit-preview-request.json')}catch{}return results;})()`,{timeoutMs:300000});
 fs.writeFileSync(__dirname+'/batch-results.json',JSON.stringify(results));
 const after=await c.evaluate('({templates:__warzoneCommands.report().snapshot.templates,factories:__warzoneCommands.report().snapshot.factories})');
 fs.writeFileSync(__dirname+'/batch-game-state.json',JSON.stringify({before,after},null,2));
 console.log(JSON.stringify({count:results.length,failed:results.filter(r=>!r.native.ok).map(r=>({name:r.name,expected:r.expectedFailure,reason:r.native.reason})),errors:c.errors}));c.screen('after-batch');
}finally{c.close()}})().catch(e=>{console.error(e);process.exitCode=1});
