/* Complete unit thumbnails rendered by Warzone, from the current game's actual stats. */
(() => {
  'use strict';
  if(window.WarzoneUnitPreviews)return;
  const host=window.parent?.WarzoneHost?window.parent:window,doc=host.document;
  let module=null,player=null,lastTime=-1,pending=null,serial=0,disposed=false,scrollUntil=0;
  const deferDuringScroll=event=>{if(event.target.closest?.('#wt-sidebar-catalogue,#quick-towers-structures'))scrollUntil=performance.now()+180;};
  for(const d of new Set([doc,document]))d.addEventListener('scroll',deferDuringScroll,{capture:true,passive:true});
  const cache=new Map(),failures=new Map(),history=[];
  const text=s=>(host.WarzoneI18n||window.WarzoneI18n)?.text?.(s)||s;
  function descriptor(d){
    if(Number.isInteger(d?.structureId)&&d.structureId>0)return {structureId:d.structureId};
    if(typeof d?.structure==='string'&&d.structure)return {structure:d.structure};
    const id=v=>typeof v==='string'?v:v?.id||'';
    const valid=v=>v&&!/null/i.test(id(v))&&id(v)!=='AutoRepair';
    let turrets=d?.turrets?.length?d.turrets:valid(d?.brain)?[d.brain]:d?.weapons?.length?d.weapons:[d?.construct,d?.repair,d?.ecm,d?.sensor].filter(valid).slice(0,1);
    return {body:id(d?.body),propulsion:id(d?.propulsion),turrets:(turrets||[]).map(id).filter(Boolean)};
  }
  const keyOf=d=>JSON.stringify(descriptor(d));
  function reset(){cache.clear();failures.clear();pending=null;history.length=0;}
  function visible(e){const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&r.bottom>0&&r.right>0&&r.top<host.innerHeight&&r.left<host.innerWidth&&!e.closest('[hidden]');}
  function paint(e,key){
    const entry=cache.get(key);
    if(entry){
      if(e.dataset.previewReady!==key){const image=doc.createElement('img');image.alt='';image.src=entry.src;image.draggable=false;
        // Android draws Build previews with the existing battle-button overlay.
        // Keep their layout in the span, without painting a second WebView image.
        if(host.NativeBattleControls&&e.closest('#wt-sidebar-catalogue')){image.dataset.nativeBuildPreview='true';image.dataset.nativePreviewKey=entry.native.nonce;image.style.setProperty('display','none','important');}
        e.replaceChildren(image);e.dataset.previewReady=key;e.dataset.previewState='ready';}
    }else {
      const failed=failures.get(key),value=text(failed?'Preview unavailable':'Loading…');
      if(e.textContent!==value||e.querySelector('img'))e.textContent=value;
      e.dataset.previewState=failed?'unavailable':'loading';delete e.dataset.previewReady;
    }
  }
  function readResult(){
    if(!pending)return;
    let reply;try{reply=JSON.parse(module.FS.readFile('/tmp/wz-unit-preview-result.json',{encoding:'utf8'}));}catch{}
    if(reply?.nonce===pending.nonce&&reply.key===pending.key){
      const work=pending;pending=null;
      try{module.FS.unlink('/tmp/wz-unit-preview-request.json');}catch{}
      try {
        if(!reply.ok||reply.player!==player||(work.design.structureId ? reply.structureId!==work.design.structureId : work.design.structure ? reply.statId!==work.design.structure : reply.body!==work.design.body||reply.propulsion!==work.design.propulsion||JSON.stringify(reply.equipment)!==JSON.stringify(work.design.turrets)))throw Error(reply.reason||'template-mismatch');
        const w=reply.width,h=reply.height;
        const limit=work.design.structure?512:256;
        if(!Number.isInteger(w)||!Number.isInteger(h)||w<1||h<1||w>limit||h>limit)throw Error('invalid-preview');
        const pixels=module.FS.readFile('/tmp/wz-unit-preview-result.rgba');if(pixels.length!==w*h*4)throw Error('incomplete-preview');
        const canvas=doc.createElement('canvas');canvas.width=w+12;canvas.height=h+12;
        const context=canvas.getContext('2d');context.putImageData(new ImageData(new Uint8ClampedArray(pixels),w,h),6,6);
        cache.set(work.key,{src:canvas.toDataURL('image/png'),native:reply});
        if(cache.size>192)cache.delete(cache.keys().next().value);
        history.push({...reply,source:'native-template-renderer'});if(history.length>200)history.shift();
      }catch(error){failures.set(work.key,String(error?.message||error));history.push({key:work.key,error:String(error?.message||error)});}
    }else if(performance.now()-pending.at>12000){failures.set(pending.key,'preview-timeout');pending=null;}
  }
  function tick(){
    if(disposed||!doc.body||doc.hidden||document.hidden)return;
    const current=window.LaunchedModule||window.Module,snapshot=window.__warzoneCommands?.report?.().snapshot||window.QuickTowers?.report?.().snapshot;
    // Quick/Maze are single-player player 0. The native consumer verifies selectedPlayer.
    const currentPlayer=Number.isInteger(snapshot?.player)?snapshot.player:window.QuickTowers&&snapshot?0:null;
    if(!current?.FS||!snapshot||!Number.isInteger(currentPlayer))return;
    if(module!==current||player!==currentPlayer||snapshot.gameTime<lastTime){module=current;player=currentPlayer;reset();}
    lastTime=snapshot.gameTime;readResult();
    for(const e of new Set([doc,document].flatMap(d=>Array.from(d.querySelectorAll('[data-wz-unit-preview]'))))){
      if(!visible(e))continue;
      let design;try{design=descriptor(JSON.parse(e.dataset.wzUnitPreview));}catch{continue;}
      const key=keyOf(design);paint(e,key);
      if(pending||cache.has(key)||failures.has(key)||performance.now()<scrollUntil)continue;
      if(!design.structureId&&!design.structure&&(!design.body||!design.propulsion)){failures.set(key,'incomplete-template');paint(e,key);continue;}
      const work={nonce:'unit-preview-'+Date.now()+'-'+(++serial),key,player,design};
      try{module.FS.writeFile('/tmp/wz-unit-preview-request.json.tmp',JSON.stringify(work));module.FS.rename('/tmp/wz-unit-preview-request.json.tmp','/tmp/wz-unit-preview-request.json');pending={...work,at:performance.now()};}
      catch{failures.set(key,'preview-unavailable');}
    }
  }
  const timer=setInterval(tick,100);
  // All Build catalogues share the Android preference, including the MP WebView.
  // This changes real layout bounds, never CSS zoom, native models or footprints.
  function buildGridGeometry(height,width){
    let level=5;try{level=Number((window.WarzoneLanguageAndroid||host.WarzoneLanguageAndroid)?.menuItemSize?.())||5;}catch{}
    level=Math.max(1,Math.min(10,Math.round(level)));
    // The original catalogue used56px pictures. With name/cost underneath,
    // level1 needs114px cards at a normal viewport; level5 retains two rows.
    const standard=Math.max(76,Math.floor((height-6)/2)),normal=Math.max(76,Math.min(114,standard*.7));
    const row=Math.floor(level<=5?normal+(standard-normal)*(level-1)/4:standard+(Math.max(76,height)-standard)*(level-5)/5);
    const columns=level>=8?1:2;
    const font=Math.max(11,Math.min(12+(level-1)*.5,(width/columns-24)/10,row*.12));
    return {level,columns,row,font};
  }
  function sizeBuildGrid(list,height){
    const g=buildGridGeometry(height,list.clientWidth);
    for(const [key,value] of Object.entries({'--wt-menu-columns':String(g.columns),'--wt-menu-card-font':g.font+'px'}))
      if(list.style.getPropertyValue(key)!==value)list.style.setProperty(key,value);
    list.dataset.menuItemSize=String(g.level);return g;
  }
  // Scroll full-height cards without turning a drag into a selection.
  function attachPickerDrag(list) {
    const win=list.ownerDocument.defaultView;
    let drag=null,ignoreClick=false,frame=0,speed=0,last=0;
    list.style.setProperty('touch-action','none','important');
    function stop(){if(frame)win.cancelAnimationFrame(frame);frame=0;speed=0;}
    function move(event){
      if(!drag||event.pointerId!==drag.id)return;
      const distance=drag.y-event.clientY;
      if(!drag.moved&&Math.abs(distance)>7&&Math.abs(distance)>=Math.abs(event.clientX-drag.x)){
        drag.moved=true;list.setPointerCapture(event.pointerId);
      }
      if(!drag.moved)return;
      list.scrollTop=drag.scroll+distance;
      const dt=event.timeStamp-drag.time;if(dt>0)speed=(drag.previousY-event.clientY)/dt;
      drag.previousY=event.clientY;drag.time=event.timeStamp;
      event.preventDefault();
    }
    function coast(time){
      frame=0;if(!list.isConnected||!list.clientHeight)return;
      const elapsed=Math.max(0,time-last),dt=Math.min(32,elapsed);last=time;const before=list.scrollTop;
      list.scrollTop+=speed*dt;speed*=Math.pow(.92,elapsed/16);
      if(Math.abs(speed)>.02&&Math.abs(list.scrollTop-before)>.1)frame=win.requestAnimationFrame(coast);
    }
    list.addEventListener('pointerdown',event=>{
      if(!event.isPrimary||event.button!==0)return;stop();ignoreClick=false;
      drag={id:event.pointerId,x:event.clientX,y:event.clientY,previousY:event.clientY,time:event.timeStamp,scroll:list.scrollTop,moved:false};
    });
    list.addEventListener('pointermove',move,{passive:false});
    list.addEventListener('pointerup',event=>{
      if(!drag||event.pointerId!==drag.id)return;move(event);
      const moved=drag.moved;drag=null;if(!moved)return;
      ignoreClick=true;event.preventDefault();speed=Math.max(-2,Math.min(2,speed));last=win.performance.now();frame=win.requestAnimationFrame(coast);
    },{passive:false});
    list.addEventListener('pointercancel',()=>{if(drag?.moved)ignoreClick=true;drag=null;stop();});
    list.addEventListener('click',event=>{if(ignoreClick){event.preventDefault();event.stopImmediatePropagation();ignoreClick=false;}},true);
    return true;
  }
  // Both tiered games retain their own rules and controls; only geometry is shared.
  function mountBuildGrid(list){
    if(list.parentElement?.classList.contains('wt-tier-grid-wrap'))return;
    const wrap=doc.createElement('div'),track=doc.createElement('span'),thumb=doc.createElement('i');
    attachPickerDrag(list);
    wrap.className='wt-tier-grid-wrap';track.className='wt-tier-grid-track';track.setAttribute('aria-hidden','true');track.append(thumb);
    list.before(wrap);wrap.append(list,track);list.tabIndex=0;list.setAttribute('aria-label','Available defences; scroll for more');
    let frame=0;
    const update=()=>{frame=0;const h=list.clientHeight;if(!h)return;
      const row=sizeBuildGrid(list,h).row+'px';if(list.style.getPropertyValue('--wt-tier-row')!==row)list.style.setProperty('--wt-tier-row',row);
      const range=list.scrollHeight-h;track.hidden=range<2;
      if(range>0){const height=Math.max(22,h*h/list.scrollHeight);thumb.style.height=height+'px';thumb.style.transform=`translateY(${list.scrollTop/range*(h-height)}px)`;}
    };
    const schedule=()=>{if(!frame)frame=host.requestAnimationFrame(update);};
    list.addEventListener('scroll',schedule,{passive:true});
    new host.ResizeObserver(schedule).observe(wrap);
    new host.MutationObserver(schedule).observe(list,{childList:true});schedule();
  }
  window.addEventListener('pagehide',()=>{disposed=true;clearInterval(timer);for(const d of new Set([doc,document]))d.removeEventListener('scroll',deferDuringScroll,true);reset();},{once:true});
  window.WarzoneUnitPreviews={descriptor,key:keyOf,refresh:tick,mountBuildGrid,buildGridGeometry,sizeBuildGrid,thumbnail:d=>cache.get(keyOf(d))||null,
    report:()=>({cached:cache.size,pending:pending&&{key:pending.key,nonce:pending.nonce},failures:[...failures],history:history.slice()})};
})();
