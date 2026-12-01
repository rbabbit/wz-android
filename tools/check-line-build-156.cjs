'use strict';
// Actual queue/UI functions with a bounded native API. Emulator evidence is separate.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const old=require('./check-construction-recovery-052.cjs'),root=old.root,checks=[];
const helper=fs.readFileSync(path.join(root,'app/src/main/assets/warzone/ui/build-native.js'),'utf8');
const rects=JSON.parse(fs.readFileSync(path.join(root,'work/line-build-156/baseline-native-model-rects.json')));
const pendingChecks=[];
const check=(name,body)=>{const result=body();if(result?.then)pendingChecks.push(result.then(()=>checks.push(name)));else checks.push(name);};
function fixture(){
 const f=old.fixture(),c=f.c;
 c.wtcmd_buildings=Object.fromEntries(f.catalog.buildings.map(b=>[b.id,b]));
 c.wtcmd_native=Object.fromEntries(f.catalog.buildings.map(b=>[b.id,{group:'Building',value:{}}]));
 const read=c.includeJSON;c.includeJSON=n=>n==='structure-model-clearance-154.json'?{Tower:rects.PillBox5}:read(n);
 c.structureCanFit=()=>true;
 const head='const job = wtcmd_jobs.filter(function (j) { return j.id === ids[0]; })[0];';
 const fn=c.wtcmd_tickBuildsImpl.toString();assert.equal(fn.split(head).length,2);
 vm.runInContext('wtcmd_tickBuildsImpl='+fn.replace(head,'const job = wtcmd_nextBuild156(ids,droid);')+';\n'+helper,c);
 for(const name of ['wtcmd_poll','wtcmd_siteQueueState']){
  const fn=c[name].toString().replaceAll('(wtcmd_workers[String(d.id)]||[])[0]===job.id','wtcmd_nextBuild156(wtcmd_workers[String(d.id)]||[])?.id===job.id')
   .replaceAll('ids[0] === job.id','wtcmd_nextBuild156(ids)?.id === job.id');
  vm.runInContext(name+'='+fn+';',c);
 }
 const worker=f.truck(10);f.setBuilders([worker]);f.setSelected([worker]);return {...f,worker};
}
check('Native model clearance reserves enlarged neighbours before a foundation exists',()=>{
 const f=fixture(),a=f.job('a',{x:20,y:20,status:'queued'});f.add(a);
 assert.equal(f.c.wtcmd_reservationError(f.job('b',{x:21,y:20}),false),'site-too-close');
 assert.equal(f.c.wtcmd_reservationError(f.job('c',{x:22,y:20}),false),'');
});
check('An obstructed line site remains retryable while the next valid site gets a native order',()=>{
 const f=fixture(),a=f.job('blocked',{status:'blocked',reason:'invalid-site',linePlacement:'session:1'}),b=f.job('next',{x:10,status:'queued'});
 f.add(a);f.add(b);f.c.wtcmd_tickBuildsImpl();
 assert.equal(a.status,'blocked');assert.equal(a.reason,'invalid-site');assert.deepEqual(old.clone(f.c.wtcmd_workers[10]),['blocked','next']);
 assert.equal(f.orders.at(-1).x,10);assert.equal(b.status,'working');assert.deepEqual(old.clone(a.workers),[10]);
});
check('Single-site and module FIFO dependencies retain their existing blocked-head behaviour',()=>{
 for(const extra of [{},{linePlacement:'session:1',parentId:99}]){
  const f=fixture();f.add(f.job('blocked',{status:'blocked',reason:'invalid-site',...extra}));f.add(f.job('next',{x:10,status:'queued'}));
  f.c.wtcmd_tickBuildsImpl();assert.equal(f.orders.length,0);
 }
});
check('Manual replacement movement and Stop never restart deferred line work',()=>{
 const f=fixture();f.add(f.job('blocked',{status:'blocked',linePlacement:'s:1',issued:{10:4000}}));f.add(f.job('next',{x:10,status:'queued'}));
 f.worker.order=77;f.c.wtcmd_tickBuildsImpl();assert.equal(f.orders.length,0);assert.equal(f.c.wtcmd_workers[10].length,0);
 f.worker.order=0;f.c.gameTime+=2000;f.c.wtcmd_tickBuildsImpl();assert.equal(f.orders.length,0);
});
check('Travel status and cancellation follow the actual active job beyond a blocked line site',()=>{
 for(const cancel of ['next','blocked']){
  const f=fixture(),a=f.job('blocked',{status:'blocked',reason:'invalid-site',linePlacement:'s:1'}),b=f.job('next',{x:10,status:'queued'});
  f.add(a);f.add(b);f.c.wtcmd_tickBuildsImpl();assert.equal(f.c.wtcmd_siteQueueState(b,[f.worker]),'travelling');
  const count=f.orders.length,result=f.dispatch('cancel-job',{jobId:cancel});assert.equal(result.ok,true);
  if(cancel==='next'){assert.equal(f.orders.at(-1).order,f.c.DORDER_STOP);assert.equal(b.status,'cancelled');assert.equal(a.status,'blocked');}
  else {assert.equal(f.orders.length,count);assert.equal(b.status,'working');assert.equal(a.status,'cancelled');}
 }
});
check('Only an explicitly identified line receives the independent-site policy',()=>{
 const f=fixture();const plan=f.c.wtcmd_planBuild({nonce:'line',itemId:'Tower',x:20,y:20,workerIds:[10],session:'match-build',linePlacement:1});
 assert.equal(plan.job.linePlacement,'match-build:1');
 for(const linePlacement of [undefined,-1,0,1.2,'1'])assert.equal(f.c.wtcmd_planBuild({nonce:'tap',itemId:'Tower',x:30,y:20,workerIds:[10],session:'match-build',linePlacement}).job.linePlacement,undefined);
});
check('Dragged points use exact native Q16 bounds; exempt walls stay contiguous',()=>{
 const u=old.uiFunctions(['lineTiles'],{LINE_LIMIT:64,nativeBuildGeometry:()=>rects});
 const b={id:'PillBox5',width:1,breadth:1};
 assert.deepEqual(old.clone(u.lineTiles(b,{x:0,y:0},{x:6,y:0}).points),[0,2,4,6].map(x=>({x,y:0})));
 assert.deepEqual(old.clone(u.lineTiles(b,{x:6,y:6},{x:0,y:0}).points),[6,4,2,0].map(x=>({x,y:x})));
 assert.equal(u.lineTiles({id:'A0HardcreteMk1Wall',width:1,breadth:1},{x:0,y:0},{x:6,y:0}).points.length,7);
 assert.equal(u.lineTiles(b,{x:0,y:0},{x:200,y:0}).points.length,64);
});
check('Picker hide and acceptance return retain the selected item, native group, category and scroll',()=>{
 const item={id:'Tower',kind:'DEFENSE',category:'DEFENCES'},nodes=new Map();
 const node=id=>{if(!nodes.has(id))nodes.set(id,{hidden:false,scrollTop:211,setAttribute(){},focus(){}});return nodes.get(id);};
 const u=old.uiFunctions(['beginPlacement','returnBuildPicker'],{
  availableBuildings:()=>[item],cancelLinePlacement(){},refreshBuildSelection(){},prepareBuildGeometry(){},renderSidebar(){},updateHUD(){},updateHeaderMenus(){},requestState(){},element:node,
  host:{WarzoneHost:{restoreBattlefield(){}}},document:{getElementById:node},window:{WarzoneTerrain:{active(){}},WarzoneBuildDisplay:{clearPreview(){}},dispatchEvent(){}},Event:class{},
 });
 Object.assign(u.state,{category:'DEFENCES',scroll:{},serial:0,placementGeneration:0,stopGeneration:0,nativeBuildGroup:[10,11]});
 u.beginPlacement('Tower');assert.equal(u.state.buildOpen,false);assert.equal(u.state.placement,item);assert.equal(u.state.scroll['sidebar-DEFENCES'],211);
 assert.deepEqual(u.state.nativeBuildGroup,[10,11]);
 u.returnBuildPicker(item,u.state.session,u.state.placementGeneration,0);assert.equal(u.state.buildOpen,true);assert.equal(node('wt-build-sidebar').hidden,false);
 assert.equal(u.state.scroll['sidebar-DEFENCES'],211);assert.deepEqual(u.state.nativeBuildGroup,[10,11]);
});
check('Late replies cannot reopen a cancelled, replaced, stopped or navigated placement',()=>{
 for(const change of [s=>++s.placementGeneration,s=>++s.stopGeneration,s=>s.session='new',s=>s.placement={},s=>s.page='players',s=>s.exitingBuild=true]){
  const item={},u=old.uiFunctions(['returnBuildPicker'],{element(){throw Error('Stale reply touched picker');},window:{__towersHtml:{isEnded:()=>false}}});
  Object.assign(u.state,{placement:item,session:'s',placementGeneration:3,stopGeneration:2,buildOpen:false});change(u.state);
  u.returnBuildPicker(item,'s',3,2);assert.equal(u.state.buildOpen,false);
 }
});
check('The existing startup decorator targets FFA/Challenge/Duel/Campaign as well as Towers and MP',()=>{
 const s=fs.readFileSync(path.join(root,'app/src/main/assets/warzone/ui/vtol-controls.js'),'utf8');
 for(const n of ['ffa-commands.js','challenge-commands.js','duel-commands.js','campaign-bridge.js','warzone-towers-commands.js','build-native.js','wtcmd_nextBuild156(ids,droid)'])assert(s.includes(n),n);
 for(const file of ['scenario/warzone-towers-commands.js','scenario/ffa/commands.js','campaign/commands.js','app/src/main/assets/multiplayer/mobile-ui-runtime.js']){
  const s=fs.readFileSync(path.join(root,file),'utf8');assert.equal(s.split('const job = wtcmd_jobs.filter(function (j) { return j.id === ids[0]; })[0];').length,2,file);
 }
});
check('An immediate drag while native geometry warms is consumed without guessed points or camera fallback',()=>{
 let cancelled=false,notice='';
 const u=old.uiFunctions(['beginLinePlacement','updateLinePlacement','endLinePlacement'],{
  canLinePlace:()=>true,nativeBuildGeometry:()=>null,prepareBuildGeometry(){},lineTerrainPoint:(x,y)=>({x,y}),lineActive:()=>true,
  buildSelectionView:()=>'',lineTiles(){throw Error('Guessed native footprint');},cancelLinePlacement(){cancelled=true;},notify:t=>notice=t,
  window:{__towersHtml:{isEnded:()=>false},__kalaWarzoneTouch:{report:()=>({})}},
 });
 Object.assign(u.state,{placement:{id:'Tower',kind:'DEFENSE'},nativeBuildGroup:[10],lineDrafts:new Map(),lineSerial:0});
 const token=u.beginLinePlacement(10,10);assert.equal(token,1);assert.equal(u.state.lineDrafts.get(token).points.length,0);
 assert.equal(u.endLinePlacement(token,14,10),true);assert(cancelled);assert.match(notice,/footprint/);
});
check('A pending constructor handoff keeps the picker visible and arms only a confirmed group',async()=>{
 for(const outcome of ['selected','failed','back']){
  let resolve,first=true;const pending=new Promise(r=>resolve=r),item={id:'Tower',kind:'DEFENSE',category:'DEFENCES'},nodes=new Map();
  const node=id=>{if(!nodes.has(id))nodes.set(id,{hidden:false,scrollTop:120,setAttribute(){},focus(){}});return nodes.get(id);};
  const u=old.uiFunctions(['beginPlacement','waitForPlacementSelection'],{
   availableBuildings:()=>[item],cancelLinePlacement(){},refreshBuildSelection:()=>{if(first){first=false;return pending;}return null;},renderSidebar(){},prepareBuildGeometry(){},
   updateHUD(){},updateHeaderMenus(){},requestState(){},element:node,notify(){},
   host:{WarzoneHost:{restoreBattlefield(){}}},document:{getElementById:node},window:{WarzoneTerrain:{active(){}},WarzoneBuildDisplay:{clearPreview(){}},dispatchEvent(){}},Event:class{},
  });
  Object.assign(u.state,{category:'DEFENCES',scroll:{},serial:0,placementGeneration:0,stopGeneration:0,menuRevision:0,nativeBuildGroup:[],buildOpen:true});
  u.beginPlacement('Tower');assert.equal(u.state.buildOpen,true);assert.equal(u.state.placement,undefined);assert.equal(u.state.pendingItem,'Tower');
  if(outcome==='selected')u.state.nativeBuildGroup=[10];
  if(outcome==='back'){++u.state.menuRevision;u.state.buildOpen=false;u.state.nativeBuildGroup=[10];}
  resolve([]);await Promise.resolve();await Promise.resolve();await Promise.resolve();
  assert.equal(u.state.pendingItem,'');
  if(outcome==='selected'){assert.equal(u.state.placement,item);assert.equal(u.state.buildOpen,false);}
  else{assert.equal(u.state.placement,undefined);assert.equal(u.state.buildOpen,outcome==='failed');}
 }
});
Promise.all(pendingChecks).then(()=>{
const record={passed:true,checks,actualNativeEngineExecuted:false,emulatorVerification:'required separately'};
fs.writeFileSync(path.join(root,'work/line-build-156/SOURCE-CHECKS.json'),JSON.stringify(record,null,2));console.log(JSON.stringify(record));

}).catch(error=>{console.error(error);process.exitCode=1;});
