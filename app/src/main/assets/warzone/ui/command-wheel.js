/* Optional Command Wheel. Existing controls remain the command/permission authority. */
(() => {
  'use strict';
  if (window.WarzoneCommandWheel) return;
  const D=document, A='/warzone/ui/', ICON=A+'icons/';
  const state={open:false,units:false,menu:false,mode:'',busy:false,active:'',actions:[],error:'',mounted:false};
  let root, gameWindow, documents=new WeakSet(), lastMode='', lastStatus='', lastPower='', actionSerial=0;
  const game=()=>D.getElementById('warzone-game-frame')?.contentWindow;
  const docs=()=>[D,game()?.document].filter(Boolean);
  const find=selector=>{for(const doc of docs()){const e=doc.querySelector(selector);if(e)return e;}return null;};
  const targets={build:['#wt-open-build'],research:['#blocknight-tech'],factory:['#wt-open-factory'],queue:['#wt-open-queue'],
    combat:['#wt-campaign-all-combat','#wt-all-combat','#blocknight-combat','#blocknight-select-all'],
    repair:['#wt-campaign-repair','#wt-repair','#blocknight-repair'],patrol:['#blocknight-auto-fight','#blocknight-patrol'],
    base:['#blocknight-base'],stop:['#blocknight-stop','[data-command="stop"]'],trucks:['#wt-select-trucks','[data-command="trucks"]'],
    deselect:['#wt-deselect-units','[data-command="deselect"]'],demolish:['#wt-demolish','[data-command="demolish"]'],
    intelligence:['#wt-intelligence','[data-command="intelligence"]'],players:['#wt-open-players'],music:['#blocknight-music'],
    help:['#blocknight-help'],save:['#blocknight-save'],rewards:['#blocknight-rewards'],satellite:['#blocknight-lassat'],
    select:['#wt-select-move'],all:['#blocknight-select-all','[data-command="all-units"]'],
    box:['#blocknight-box-select'],queueOrders:['#blocknight-queue-orders'],nextWave:['#warzone-towers-next-wave']};
  const target=key=>{for(const s of targets[key]||[]){const e=find(s);if(e)return e;}return null;};
  const specs={build:['Build','stack'],research:['Research','flask'],factory:['Manufacture','factory'],combat:['All Combat','crosshair'],
    patrol:['Patrol','map-pin'],units:['Units','stack-plus'],base:['Base','house'],stop:['Stop','hand-palm'],trucks:['Trucks','truck'],
    deselect:['Deselect','deselect'],demolish:['Demolish','demolish'],repair:['Repair','wrench'],intelligence:['Intelligence','question'],
    queue:['Orders','stack-plus'],players:['Players','users'],music:['Music','music-notes'],help:['Help & controls','question'],save:['Save game','save'],
    return:['Return to main menu','sign-out'],rewards:['Rewards','crystal'],satellite:['Satellite','crosshair'],menu:['Menu','menu'],
    follow:['Follow convoy','map-pin'],speed:['Convoy speed','fast-forward'],start:['Start escort','play'],map:['Map view','map-pin'],
    t1:['T1','stack'],t2:['T2','stack'],t3:['T3','stack'],t4:['T4','stack'],
    select:['Select / move','crosshair'],all:['All units','stack'],box:['Box select','deselect'],
    queueOrders:['Queue orders','stack-plus'],nextWave:['Skip wave','fast-forward']};
  // Reuse shipped icons; no substitute game models or engine imagery.
  const availableIcons=new Set(['stack','flask','stack-plus','crosshair','map-pin','house','hand-palm','deselect','wrench','question','music-notes','save','crystal','x','caret-down','truck','factory','menu','users','sign-out','demolish','fast-forward','play']);
  const img=name=>'<img alt="" draggable="false" src="'+ICON+(availableIcons.has(name)?name:'stack')+'.svg">';
  const button=(key,label)=>'<button type="button" data-cw="'+key+'" aria-label="'+(label||specs[key]?.[0]||key)+'">'+img(specs[key]?.[1]||key)+'<span>'+(label||specs[key]?.[0]||key)+'</span></button>';
  const sector=(key,index)=>'<button type="button" data-cw="'+key+'" style="--sector:'+index+'" aria-label="'+specs[key][0]+'"><span class="cw-sector-label">'+img(specs[key][1])+'<span>'+specs[key][0]+'</span><small hidden></small></span></button>';
  function style(doc,frame=false){
    if(documents.has(doc))return;documents.add(doc);doc.documentElement.dataset.commandUi='wheel';
    if(frame)doc.documentElement.classList.add('cw-frame');
    const link=doc.createElement('link');link.rel='stylesheet';link.href=A+'command-wheel.css';doc.head.appendChild(link);
  }
  function mount(){
    style(D);root=D.createElement('section');root.id='cw-root';root.setAttribute('aria-label','Command Wheel interface');
    root.innerHTML='<header id="cw-header"><strong id="cw-brand" aria-label="Strategy by Design - Warzone 2100"><img src="'+A+'command-wheel-brand.png" alt="Strategy by Design - Warzone 2100"></strong><span id="cw-match"></span><div>'+button('save','Save')+button('menu')+'</div></header>'+
      '<div id="cw-wheel" hidden aria-label="Battle commands"><img id="cw-disc" alt="" src="'+A+'command-wheel-base.png"><img id="cw-active" alt="" hidden src="'+A+'command-wheel-active.png"><div id="cw-sectors"></div><button type="button" id="cw-centre" data-cw="close" aria-label="Close command wheel">'+img('x')+'</button></div>'+
      '<section id="cw-units" hidden aria-label="Unit controls"><header><strong>UNIT CONTROLS</strong><small id="cw-count"></small></header><div>'+['select','all','trucks','deselect','box','queueOrders','stop','demolish','repair','intelligence'].map(k=>button(k)).join('')+'</div></section>'+
      '<aside id="cw-menu" hidden aria-label="Game menu"><header><strong>MENU</strong><button type="button" class="cw-panelclose" data-cw="close" aria-label="Close game menu">'+img('caret-down')+'</button></header>'+['save','queue','players','music','help','rewards','satellite','return'].map(k=>button(k)).join('')+'</aside>'+
      '<div id="cw-shortcuts"><button type="button" data-cw="wheel" aria-label="Open command wheel" aria-expanded="false">'+img('stack')+'<small id="cw-badge"></small></button>'+button('base')+button('stop')+'</div>'+
      '<div id="cw-flags"><button type="button" data-cw="combat">All Combat</button><button type="button" data-cw="repair">Repair</button></div>'+
      '<div id="cw-target" hidden role="status"><span></span><button type="button" data-cw="cancel">Cancel</button></div>'+
      '<div id="cw-power" hidden><span></span><progress max="100" value="0" aria-label="Available power"></progress></div><p id="cw-notice" role="status" hidden></p>'+
      '<aside id="cw-wave" hidden aria-label="Wave status"><div><strong></strong><small></small></div>'+button('nextWave')+'</aside>';
    root.insertAdjacentHTML('beforeend','<div id="cw-radar-frame" hidden aria-hidden="true"><img src="'+A+'command-wheel-north.png" alt=""></div>');
    root.querySelector('#cw-header').appendChild(root.querySelector('#cw-wave'));
    D.body.appendChild(root);state.mounted=true;
    root.addEventListener('pointerdown',e=>e.stopPropagation());root.addEventListener('pointerup',e=>e.stopPropagation());
    root.addEventListener('click',e=>{const b=e.target.closest('button[data-cw]');if(!b||b.disabled)return;e.preventDefault();e.stopPropagation();invoke(b.dataset.cw);});
  }
  const waveCommands=()=>state.mode==='towers'||state.mode==='survival';
  const fullCommands=()=>state.mode==='campaign'||state.mode==='skirmish'||state.mode==='multiplayer'||waveCommands();
  const inPlaceMenu=()=>state.mode==='quick'||state.mode==='maze'||fullCommands();
  function show(){
    D.documentElement.dataset.cwOpen=String(state.open||state.menu);
    root.querySelector('#cw-wheel').hidden=!(state.open||inPlaceMenu()&&state.menu);root.querySelector('#cw-units').hidden=!state.units;
    root.querySelector('#cw-menu').hidden=!state.menu||inPlaceMenu();
    root.querySelector('#cw-wheel').classList.toggle('cw-options',state.mode==='quick'&&state.menu);
    root.querySelector('#cw-centre').setAttribute('aria-label',inPlaceMenu()&&state.menu?'Back to command wheel':'Close command wheel');
    root.querySelector('[data-cw="wheel"]').setAttribute('aria-expanded',String(state.open));
  }
  function collapse(){state.open=false;state.units=false;state.menu=false;show();}
  async function leavePanels(){
    const g=game(), c=g?.__warzoneCommands;
    if(state.mode==='quick'||state.mode==='maze')g?.QuickTowers?.closeCommandWheelBuild?.();
    const t=g?.__kalaWarzoneTouch;
    if(t?.prepareHeaderMenu?.('commands')===false)return false;
    const s=c?.report?.();if(s?.buildOpen||s?.placement||s?.nativeMenu==='build'||s?.exitingBuild)await c.selectMode?.();
    await c?.close?.();await g?.__warzoneIntelligence?.close?.();window.TowersStatus?.close?.();
    return true;
  }
  function panelOpened(key){
    const g=game(), c=g?.__warzoneCommands?.report?.();
    if(key==='build')return Boolean(c?.buildOpen||c?.placement||c?.nativeMenu==='build');
    if(key==='factory')return ['factory','design','saved'].includes(c?.page);
    if(key==='queue'||key==='players')return c?.page===key;
    if(key==='research')return g?.__blockNightResearch?.report?.().open===true;
    if(key==='intelligence')return g?.__warzoneIntelligence?.isOpen?.()===true;
    return true;
  }
  async function clickExisting(key){
    const b=target(key);if(!b||b.disabled||b.getAttribute('aria-disabled')==='true')return false;
    b.click();
    // Existing handlers own asynchronous native exits and research opening.
    // Observe their result instead of treating a dispatched click as success.
    const deadline=Date.now()+2500;
    while(!panelOpened(key)&&Date.now()<deadline&&!game()?.__towersHtml?.isEnded?.())
      await new Promise(resolve=>setTimeout(resolve,40));
    return panelOpened(key);
  }
  function controlState(key,context){
    const g=game(), quick=state.mode==='quick'||state.mode==='maze';
    const mp=g?.PcMultiplayerState;
    const observer=state.mode==='multiplayer'&&(mp?.canIssueOrders===false||mp?.spectator===true||
      Number.isInteger(mp?.realPlayer)&&Number.isInteger(mp?.player)&&mp.realPlayer!==mp.player);
    if(observer&&!['wheel','menu','close','return','music','players'].includes(key))return {enabled:false};
    if((state.mode==='quick'&&['save','music','speed'].includes(key))||quick&&['build','map','follow','speed','start','intelligence','t1','t2','t3','t4'].includes(key))
      return (context?context.quick:g?.QuickTowers?.commandWheelControls?.())?.[key]||{enabled:false};
    if(['wheel','menu','close','units','return','cancel'].includes(key))return {enabled:true,active:key==='units'&&state.units};
    const b=target(key), c=context?context.commands:g?.__warzoneCommands?.report?.();
    let active=b?.getAttribute('aria-pressed')==='true'||b?.getAttribute('aria-expanded')==='true'||b?.classList.contains('active');
    if(key==='build')active=Boolean(c?.buildOpen||c?.placement||c?.nativeMenu==='build');
    if(key==='factory')active=['factory','design','saved'].includes(c?.page);
    if(key==='research')active=context?context.researchOpen:g?.__blockNightResearch?.report?.().open===true;
    return {enabled:Boolean(b&&!b.disabled&&b.getAttribute('aria-disabled')!=='true'),active};
  }
  function notice(text){const n=root.querySelector('#cw-notice');n.textContent=text;n.hidden=false;clearTimeout(n._timer);n._timer=setTimeout(()=>n.hidden=true,2300);}
  async function invoke(key){
    if(key==='close'&&inPlaceMenu()&&state.menu){++actionSerial;state.menu=false;state.open=true;lastMode='';update();show();return;}
    if(key==='close'){++actionSerial;if(state.mode==='quick'||state.mode==='maze')game()?.QuickTowers?.closeCommandWheelBuild?.();collapse();update();return;}
    if(state.busy)return;
    const serial=++actionSerial;state.busy=true;
    state.actions.push({key,at:Date.now()});if(state.actions.length>40)state.actions.shift();
    try{
      if(key==='wheel'){if(state.open){collapse();return;}if(!await leavePanels()||serial!==actionSerial)return;state.open=true;state.menu=false;state.units=false;show();return;}
      if(key==='menu'){if(state.menu){collapse();return;}if(!await leavePanels()||serial!==actionSerial)return;collapse();state.menu=true;lastMode='';update();show();return;}
      if(key==='units'){state.units=!state.units;state.open=true;state.menu=false;state.active=state.units?'units':'';show();return;}
      if(key==='cancel'){game()?.__warzoneCommands?.cancelDemolish?.();game()?.__kalaWarzoneTouch?.releaseAll?.(true);return;}
      if(!controlState(key).enabled){notice('This control is not available right now.');return;}
      collapse();state.error='';
      if(key==='return'){
        if(find('#leave')){find('#leave').click();return;}
        if(await leavePanels())await game()?.__towersHtml?.back?.();return;
      }
      let accepted;
      if((state.mode==='quick'&&['save','music','speed'].includes(key))||(state.mode==='quick'||state.mode==='maze')&&['build','map','follow','speed','start','intelligence','t1','t2','t3','t4'].includes(key)){
        if(!await leavePanels())return;
        accepted=await game()?.QuickTowers?.commandWheelAction?.(key);
      }else accepted=await clickExisting(key);
      const failure=accepted?'':(key==='intelligence'&&game()?.__warzoneIntelligence?.report?.().lastError)||(specs[key]?.[0]||'This control')+' did not open. Please try again.';
      state.lastResult={key,accepted:Boolean(accepted),...(failure?{reason:failure}:{})};
      if(!accepted){notice(failure);return;}
      root.querySelector('#cw-notice').hidden=true;
      if(key==='combat')notice(target('combat')?.getAttribute('aria-pressed')==='true'?'All Combat enabled':'All Combat disabled');
    }catch(e){state.error=String(e);notice('The control could not open. Your game is still available.');}
    finally{state.busy=false;update();}
  }
  function panelChrome(doc,id,title,close){
    const p=doc.getElementById(id);if(!p)return;
    const page=game()?.__warzoneCommands?.report?.().page;
    const compact=id==='blocknight-research-shell'&&p.classList.contains('wt-towers-research')||id==='wt-build-sidebar'||id==='wt-command-pages'&&page==='factory';
    const target=id==='blocknight-research-shell'?p.querySelector('.bn-tech-rail'):id==='wt-build-sidebar'?p.querySelector('nav'):p;
    if(compact){
      p.querySelector(':scope > .cw-panelbar')?.remove();
      if(!target)return;
      let button=p.querySelector('.cw-inline-close');
      if(!button){button=doc.createElement('button');button.type='button';button.className='cw-inline-close cw-panelclose';button.innerHTML=img('caret-down');button.onclick=e=>{e.preventDefault();e.stopPropagation();close();};}
      button.classList.toggle('cw-factory-close',id==='wt-command-pages');
      button.setAttribute('aria-label','Close '+title);
      if(button.parentElement!==target)target.appendChild(button);
      return;
    }
    p.querySelector('.cw-inline-close')?.remove();
    if(p.querySelector(':scope > .cw-panelbar'))return;
    const bar=doc.createElement('header');bar.className='cw-panelbar';
    bar.innerHTML='<strong></strong><button type="button" class="cw-panelclose" aria-label="Close '+title+'">'+img('caret-down')+'</button>';
    bar.querySelector('strong').textContent=title;bar.querySelector('.cw-panelclose').onclick=e=>{e.stopPropagation();close();};
    p.prepend(bar);
  }

  function chrome(){
    const g=game();for(const doc of docs()){
      panelChrome(doc,'wt-command-pages','MANUFACTURING',()=>g?.__warzoneCommands?.close?.());
      panelChrome(doc,'wt-build-sidebar','BUILD',()=>g?.__warzoneCommands?.selectMode?.());
      panelChrome(doc,'blocknight-research-shell','RESEARCH',()=>g?.__blockNightResearch?.close?.());
      panelChrome(doc,'wt-intelligence-panel','INTELLIGENCE',()=>g?.__warzoneIntelligence?.handleBack?.());
      panelChrome(doc,'warzone-towers-help','HELP & CONTROLS',()=>g?.__kalaWarzoneTouch?.closeHelp?.());
      const p=doc.getElementById('wt-command-pages'), page=g?.__warzoneCommands?.report?.().page;
      if(p?.querySelector('.cw-panelbar')){
        const title={factory:'MANUFACTURING',design:'UNIT DESIGNER',saved:'BLUEPRINTS',queue:'ORDERS',players:'PLAYERS'}[page]||'COMMANDS';
        const b=p.querySelector('.cw-panelbar');b.querySelector('strong').textContent=title;b.querySelector('.cw-panelclose').setAttribute('aria-label','Close '+title);
      }
    }
  }
  function quickChrome(header){
    // Keep the actual live controls and their native handlers in one top row.
    const bar=root.querySelector('#cw-header');
    if(header&&header.parentElement!==bar)bar.appendChild(header);
    const picker=find('#quick-towers-picker');
    if(picker&&!picker.querySelector('.cw-quick-picker-close')){
      const close=D.createElement('button');close.type='button';close.className='cw-quick-picker-close cw-panelclose';
      close.setAttribute('aria-label','Close build menu');close.innerHTML=img('caret-down');
      close.onclick=e=>{e.preventDefault();e.stopPropagation();invoke('close');};picker.appendChild(close);
    }
  }
  function mazeChrome(header){
    // Reparent the real status, leaving its native handlers and updates intact.
    const bar=root.querySelector('#cw-header');
    if(header&&header.parentElement!==bar)bar.appendChild(header);
    const picker=find('#quick-towers-picker');
    if(picker&&!picker.querySelector('.cw-maze-picker-close')){
      const close=D.createElement('button');close.type='button';close.className='cw-maze-picker-close cw-panelclose';
      close.setAttribute('aria-label','Close build menu');close.innerHTML=img('caret-down');
      close.onclick=e=>{e.preventDefault();e.stopPropagation();invoke('close');};picker.appendChild(close);
    }
  }
  function radarChrome(g){
    const frame=D.getElementById('warzone-game-frame'),box=root.querySelector('#cw-radar-frame');
    const bounds=g.__kalaWarzoneTouch?.nativeSelectionBounds?.(),radar=bounds?.radar;
    const visible=state.mode!=='quick'&&state.mode!=='maze'&&radar&&frame;
    box.hidden=!visible;if(!visible){state.radar=null;return;}
    const f=frame.getBoundingClientRect(),sx=f.width/g.innerWidth,sy=f.height/g.innerHeight;
    const rect={left:f.left+radar.left*sx,top:f.top+radar.top*sy,width:(radar.right-radar.left)*sx,height:(radar.bottom-radar.top)*sy};
    if(!Object.values(rect).every(Number.isFinite)||rect.width<16||rect.height<16){box.hidden=true;state.radar=null;return;}
    box.style.left=rect.left+'px';box.style.top=rect.top+'px';box.style.width=rect.width+'px';box.style.height=rect.height+'px';
    state.radar=rect;
  }
  function update(){
    const g=game();if(!g)return;const spectator=state.mode==='multiplayer'&&(g.PcMultiplayerState?.spectator===true||g.PcMultiplayerState?.canIssueOrders===false);gameWindow=g;g.WarzoneCommandWheel=window.WarzoneCommandWheel;
    const quick=find('#quick-towers-header'), maze=find('#world-header');
    state.mode=g.__warzoneCampaign?'campaign':['ffa','challenge'].includes(g.__warzoneFfaConfig?.mode)?'skirmish':g.QuickTowers?.escort?'maze':quick?'quick':g.__warzoneSurvivalConfig?.mode==='survival'?'survival':g.__warzoneTowersWaves?'towers':find('#game-controls')?'multiplayer':'standard';
    const live=state.mode==='multiplayer'?window.PcMultiplayerSession?.phase==='game':Boolean(g.__kalaWarzoneTouch?.report?.().hudVisible||quick||maze||!find('#warzone-command-strip')?.hidden&&g.Module?.calledRun);
    const ended=(state.mode!=='multiplayer'&&g.__towersHtml?.isEnded?.())||D.body.dataset.battleEnded==='true';
    const nativeCampaign=g.__warzoneCampaign?.nativeUiActive?.()===true;
    root.hidden=!live||ended||nativeCampaign;D.documentElement.dataset.cwMode=state.mode;
    D.documentElement.dataset.cwLayout=fullCommands()?'full':state.mode;
    if(root.hidden)D.documentElement.dataset.cwWave='false';
    if(root.hidden){if(state.open||state.menu)collapse();return;}
    style(g.document,true);chrome();radarChrome(g);
    if(state.mode==='quick')quickChrome(quick);
    if(state.mode==='maze')mazeChrome(maze);
    for(const doc of docs())for(const id of ['blocknight-combat-hud','lab-ops','wt-field-centre','wt-field-toggle']){const e=doc.getElementById(id);if(e)e.style.setProperty('display','none','important');}
    const report=g.__warzoneCommands?.report?.();
    const controls={commands:report,quick:g.QuickTowers?.commandWheelControls?.(),researchOpen:g.__blockNightResearch?.report?.().open===true};
    const anyPanel=Boolean(report?.page||report?.buildOpen||controls.researchOpen||find('#warzone-towers-help-overlay:not([hidden])')||g.__warzoneIntelligence?.isOpen?.());
    const helpFrame=find('#warzone-towers-help iframe');
    if(helpFrame?.src){
      const url=new URL(helpFrame.src,location.href);
      if(url.searchParams.get('inGameUi')!=='command-wheel'){url.searchParams.set('inGameUi','command-wheel');helpFrame.src=url.href;}
    }
    // Share Campaign's full command layout. Retain supported skirmish services.
    const menuKeys=['save','queue','players','music','help'].filter(key=>target(key));
    if(state.mode==='skirmish'||waveCommands())for(const key of ['rewards','satellite']){
      const original=target(key);if(original&&original.style.display!=='none')menuKeys.push(key);
    }
    if(state.mode==='multiplayer')menuKeys.push('return');
    const keys=fullCommands()?(state.menu?menuKeys:['menu','build','factory','patrol','units','combat','research']):state.mode==='quick'&&state.menu?['save','music','speed']:state.mode==='maze'?(state.menu?['return']:['build','follow','speed','intelligence','start','menu']):state.mode==='quick'?['menu','t1','t2','t3','t4','map']:['build','factory','patrol','units','combat','research'];
    const wheelLayout=state.mode+(inPlaceMenu()&&state.menu?'-menu':'')+':'+keys.join(',');
    if(lastMode!==wheelLayout){
      root.querySelector('#cw-sectors').innerHTML=keys.map(sector).join('');
      const wheel=root.querySelector('#cw-wheel');wheel.classList.toggle('cw-full-commands',fullCommands()||state.mode==='maze');
      if(fullCommands()||state.mode==='maze'){
        const step=360/keys.length;wheel.style.setProperty('--cw-step',step+'deg');wheel.style.setProperty('--cw-start',(-step/2)+'deg');
        for(const [index,b] of [...root.querySelectorAll('#cw-sectors button')].entries()){
          const angle=index*step-90,points=['50% 50%'];
          // Extend the polygon beyond the disc; the disc clips its circular edge.
          // This makes each complete wedge tappable, including between icon/text.
          for(let a=angle-step/2;a<angle+step/2;a+=5){const t=a*Math.PI/180;points.push((50+72*Math.cos(t))+'% '+(50+72*Math.sin(t))+'%');}
          const end=(angle+step/2)*Math.PI/180;points.push((50+72*Math.cos(end))+'% '+(50+72*Math.sin(end))+'%');
          b.style.clipPath='polygon('+points.join(',')+')';
          const label=b.querySelector('.cw-sector-label'),t=angle*Math.PI/180;
          label.style.left=(50+34*Math.cos(t))+'%';label.style.top=(50+34*Math.sin(t))+'%';
        }
      }
      lastMode=wheelLayout;show();
    }
    const snapshot=report?.snapshot, selected=snapshot?.selectedUnits||snapshot?.trucks?.filter(t=>t.selected)||[];
    root.querySelector('#cw-count').textContent=selected.length+' selected';root.querySelector('#cw-badge').textContent=selected.length||'';
    for(const b of root.querySelectorAll('[data-cw]')){
      const key=b.dataset.cw, original=target(key);
      const control=controlState(key,controls);
      if(['save','rewards','satellite','help','players','queue','music'].includes(key))b.hidden=!(state.mode==='quick'&&['save','music','speed'].includes(key))&&!original||key==='satellite'&&original.style.display==='none';
      if(['base','stop'].includes(key))b.hidden=spectator||!original;
      if(b.closest('#cw-units'))b.hidden=!original;
      b.disabled=!control.enabled||(state.busy&&key!=='close');
      const active=Boolean(control.active);
      b.classList.toggle('cw-selected',active);if(['combat','repair','patrol','units'].includes(key))b.setAttribute('aria-pressed',String(active));
      if(b.closest('#cw-sectors')){
        b.setAttribute('aria-pressed',String(active));
        const label=b.querySelector('.cw-sector-label > span'),detail=b.querySelector('.cw-sector-label > small');
        if(label)label.textContent=control.label||specs[key]?.[0]||key;
        if(detail){detail.textContent=control.detail||'';detail.hidden=!control.detail;}
        b.classList.toggle('cw-locked',Boolean(control.locked));
        b.classList.toggle('cw-available',state.mode==='quick'&&/^t[1-4]$/.test(key)&&control.enabled&&!control.locked);
        if(state.mode==='quick'&&/^t[1-4]$/.test(key))b.dataset.available=String(control.enabled&&!control.locked);
        b.title=control.title||control.label||specs[key]?.[0]||key;
        b.setAttribute('aria-label',[control.label||specs[key]?.[0]||key,control.title||control.detail].filter(Boolean).join(' · '));
      }
      if(key==='repair')b.querySelector('span')&&(b.querySelector('span').textContent='Repair '+(active?'ON':'OFF'));
      if(key==='save'){const txt=original?.getAttribute('data-save-state');b.classList.toggle('cw-selected',txt==='saved');b.setAttribute('aria-label',txt==='saved'?'Game saved':'Save game');}
    }
    const sectors=[...root.querySelectorAll('#cw-sectors button')];
    state.active=['research','factory','build','units','map','follow','speed','t1','t2','t3','t4','patrol','combat']
      .find(key=>sectors.some(b=>b.dataset.cw===key)&&controlState(key,controls).active)||'';
    // A tier is more specific than its open Build picker.
    if(state.mode==='quick')state.active=['t1','t2','t3','t4'].find(key=>controlState(key,controls).active)||state.active;
    const idx=sectors.findIndex(b=>b.dataset.cw===state.active);
    const highlight=root.querySelector('#cw-active');highlight.hidden=idx<0;highlight.style.transform='rotate('+idx*60+'deg)';
    const info=find('#wt-ffa-status, #warzone-campaign-status, #mp-header-status'), wave=find('#warzone-towers-wave-hud');
    const mpRoom=window.PcMultiplayerSession?.roomSummary?.();
    const match=state.mode==='multiplayer'&&mpRoom?.mapName?mpRoom.mapName+' ['+mpRoom.maxPlayers+'P]':info?[...info.children].filter(e=>!e.hidden).map(e=>e.textContent.trim()).filter(Boolean).join(' · '):'';
    if(match!==lastStatus){root.querySelector('#cw-match').textContent=match;lastStatus=match;}
    const waveBox=root.querySelector('#cw-wave');
    waveBox.hidden=!wave?.classList.contains('visible')||state.mode==='quick'||state.mode==='maze';
    D.documentElement.dataset.cwWave=String(!waveBox.hidden);
    if(!waveBox.hidden){
      waveBox.querySelector('strong').textContent=wave.querySelector('strong')?.textContent||'';
      waveBox.querySelector('small').textContent=wave.querySelector('.wt-wave-detail')?.textContent||'';
      waveBox.querySelector('button span').textContent=target('nextWave')?.textContent||'Skip wave';
    }
    const raw=snapshot?.power??Number(find('#mp-power-value')?.textContent?.replace(/[^\d.-]/g,'')),power=Number(raw);
    const p=root.querySelector('#cw-power');p.hidden=spectator||!Number.isFinite(power)||state.mode==='maze'||state.mode==='quick';
    if(!p.hidden&&String(Math.floor(power))!==lastPower){p.querySelector('span').textContent=Math.floor(power).toLocaleString();p.querySelector('progress').value=Math.min(100,Math.max(0,power/50));lastPower=String(Math.floor(power));}
    const touch=g.__kalaWarzoneTouch?.report?.(), demolish=g.__warzoneCommands?.isDemolishing?.(),armed=touch?.autoFight;
    const t=root.querySelector('#cw-target');t.hidden=!demolish&&!armed;
    if(!t.hidden)t.querySelector('span').textContent=demolish?'DEMOLISH · Tap one of your structures':'PATROL · Tap a destination';
    root.querySelector('#cw-flags').hidden=spectator||state.mode==='maze'||state.mode==='quick'||anyPanel;
    for(const key of ['combat','repair']){const b=root.querySelector('#cw-flags [data-cw="'+key+'"]');const on=target(key)?.getAttribute('aria-pressed')==='true';if(b)b.textContent=(key==='combat'?'All Combat':'Repair')+' '+(on?'ON':'OFF');}
  }
  function handleBack(){
    if(inPlaceMenu()&&state.menu){state.menu=false;state.open=true;lastMode='';update();show();return true;}
    if(state.open||state.menu||state.units){if(state.mode==='quick'||state.mode==='maze')game()?.QuickTowers?.closeCommandWheelBuild?.();collapse();return true;}
    const g=game(),c=g?.__warzoneCommands,tech=g?.__blockNightResearch;
    if((g?.WarzoneMusic||window.WarzoneMusic)?.closeMenu?.())return true;
    if(tech?.report?.().open||tech?.report?.().opening){tech.close();return true;}
    const help=find('#warzone-towers-help-overlay');if(help&&!help.hidden){g?.__kalaWarzoneTouch?.closeHelp?.();return true;}
    if(g?.__warzoneIntelligence?.handleBack?.())return true;
    if((state.mode==='quick'||state.mode==='maze')&&g?.QuickTowers?.closeCommandWheelBuild?.())return true;
    if(c?.handlePanelBack?.())return true;
    const r=c?.report?.();if(r?.buildOpen||r?.placement||r?.nativeMenu==='build'){c.selectMode();return true;}
    if(c?.isOpen?.()){c.close();return true;}
    return false;
  }
  window.WarzoneCommandWheel={handleBack,invoke,report:()=>({...state,viewport:[innerWidth,innerHeight],game:Boolean(gameWindow)})};
  mount();update();const timer=setInterval(update,200);addEventListener('pagehide',()=>clearInterval(timer),{once:true});
})();
