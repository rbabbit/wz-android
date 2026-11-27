/* Optional Command Wheel. Existing controls remain the command/permission authority. */
(() => {
  'use strict';
  if (window.WarzoneCommandWheel) return;
  const D=document, A='/warzone/ui/', ICON=A+'icons/';
  const state={open:false,units:false,menu:false,mode:'',busy:false,active:'',actions:[],error:'',mounted:false};
  let root, gameWindow, documents=new WeakSet(), lastMode='', lastStatus='', lastPower='';
  const game=()=>D.getElementById('warzone-game-frame')?.contentWindow;
  const docs=()=>[D,game()?.document].filter(Boolean);
  const find=selector=>{for(const doc of docs()){const e=doc.querySelector(selector);if(e)return e;}return null;};
  const targets={build:['#wt-open-build'],research:['#blocknight-tech'],factory:['#wt-open-factory'],queue:['#wt-open-queue'],
    combat:['#wt-campaign-all-combat','#wt-all-combat','#blocknight-combat','#blocknight-select-all'],
    repair:['#wt-campaign-repair','#wt-repair','#blocknight-repair'],patrol:['#blocknight-auto-fight','#blocknight-patrol'],
    base:['#blocknight-base'],stop:['#blocknight-stop','[data-command="stop"]'],trucks:['#wt-select-trucks','[data-command="trucks"]'],
    deselect:['#wt-deselect-units','[data-command="deselect"]'],demolish:['#wt-demolish','[data-command="demolish"]'],
    intelligence:['#wt-intelligence','[data-command="intelligence"]'],players:['#wt-open-players'],music:['#blocknight-music'],
    help:['#blocknight-help'],save:['#blocknight-save'],rewards:['#blocknight-rewards'],satellite:['#blocknight-lassat']};
  const target=key=>{for(const s of targets[key]||[]){const e=find(s);if(e)return e;}return null;};
  const specs={build:['Build','stack'],research:['Research','flask'],factory:['Manufacture','factory'],combat:['All Combat','crosshair'],
    patrol:['Patrol','map-pin'],units:['Units','stack-plus'],base:['Base','house'],stop:['Stop','hand-palm'],trucks:['Trucks','truck'],
    deselect:['Deselect','deselect'],demolish:['Demolish','demolish'],repair:['Repair','wrench'],intelligence:['Intelligence','question'],
    queue:['Orders','stack-plus'],players:['Players','users'],music:['Music','music-notes'],help:['Help & controls','question'],save:['Save game','save'],
    return:['Return to main menu','sign-out'],rewards:['Rewards','crystal'],satellite:['Satellite','crosshair'],menu:['Menu','menu'],
    follow:['Follow convoy','map-pin'],speed:['Convoy speed','fast-forward'],start:['Start escort','play'],map:['Map view','map-pin'],
    t1:['T1','stack'],t2:['T2','stack'],t3:['T3','stack'],t4:['T4','stack']};
  // Reuse shipped icons; no substitute game models or engine imagery.
  const availableIcons=new Set(['stack','flask','stack-plus','crosshair','map-pin','house','hand-palm','deselect','wrench','question','music-notes','save','crystal','x','truck','factory','menu','users','sign-out','demolish','fast-forward','play']);
  const img=name=>'<img alt="" draggable="false" src="'+ICON+(availableIcons.has(name)?name:'stack')+'.svg">';
  const button=(key,label)=>'<button type="button" data-cw="'+key+'" aria-label="'+(label||specs[key]?.[0]||key)+'">'+img(specs[key]?.[1]||key)+'<span>'+(label||specs[key]?.[0]||key)+'</span></button>';
  function style(doc,frame=false){
    if(documents.has(doc))return;documents.add(doc);doc.documentElement.dataset.commandUi='wheel';
    if(frame)doc.documentElement.classList.add('cw-frame');
    const link=doc.createElement('link');link.rel='stylesheet';link.href=A+'command-wheel.css';doc.head.appendChild(link);
  }
  function mount(){
    style(D);root=D.createElement('section');root.id='cw-root';root.setAttribute('aria-label','Command Wheel interface');
    root.innerHTML='<header id="cw-header"><strong>WARZONE 2100</strong><span id="cw-match"></span><div>'+button('save','Save')+button('menu')+'</div></header>'+
      '<div id="cw-wheel" hidden aria-label="Battle commands"><img id="cw-disc" alt="" src="'+A+'command-wheel-base.png"><img id="cw-active" alt="" hidden src="'+A+'command-wheel-active.png"><div id="cw-sectors"></div><button type="button" id="cw-centre" data-cw="close" aria-label="Close command wheel">'+img('x')+'</button></div>'+
      '<section id="cw-units" hidden aria-label="Unit controls"><header><strong>UNIT CONTROLS</strong><small id="cw-count"></small></header><div>'+['trucks','deselect','stop','demolish','repair','intelligence'].map(k=>button(k)).join('')+'</div></section>'+
      '<aside id="cw-menu" hidden aria-label="Game menu"><header><strong>MENU</strong><button data-cw="close" aria-label="Close game menu">'+img('x')+'</button></header>'+['save','queue','players','music','help','rewards','satellite','return'].map(k=>button(k)).join('')+'</aside>'+
      '<div id="cw-shortcuts"><button type="button" data-cw="wheel" aria-label="Open command wheel" aria-expanded="false">'+img('stack')+'<small id="cw-badge"></small></button>'+button('base')+button('stop')+'</div>'+
      '<div id="cw-flags"><button type="button" data-cw="combat">All Combat</button><button type="button" data-cw="repair">Repair</button></div>'+
      '<div id="cw-target" hidden role="status"><span></span><button type="button" data-cw="cancel">Cancel</button></div>'+
      '<div id="cw-power" hidden><span></span><progress max="100" value="0" aria-label="Available power"></progress></div><p id="cw-notice" role="status" hidden></p>';
    D.body.appendChild(root);state.mounted=true;
    root.addEventListener('pointerdown',e=>e.stopPropagation());root.addEventListener('pointerup',e=>e.stopPropagation());
    root.addEventListener('click',e=>{const b=e.target.closest('button[data-cw]');if(!b||b.disabled)return;e.preventDefault();e.stopPropagation();invoke(b.dataset.cw);});
  }
  function show(){
    D.documentElement.dataset.cwOpen=String(state.open||state.menu);
    root.querySelector('#cw-wheel').hidden=!state.open;root.querySelector('#cw-units').hidden=!state.units;
    root.querySelector('#cw-menu').hidden=!state.menu;
    root.querySelector('[data-cw="wheel"]').setAttribute('aria-expanded',String(state.open));
  }
  function collapse(){state.open=false;state.units=false;state.menu=false;show();}
  async function leavePanels(){
    const g=game(), c=g?.__warzoneCommands;
    const t=g?.__kalaWarzoneTouch;
    if(t?.prepareHeaderMenu?.('commands')===false)return false;
    const s=c?.report?.();if(s?.buildOpen||s?.placement||s?.nativeMenu==='build'||s?.exitingBuild)await c.selectMode?.();
    await c?.close?.();g?.__warzoneIntelligence?.handleBack?.();window.TowersStatus?.close?.();
    return true;
  }
  function clickExisting(key){
    const b=target(key);if(!b||b.disabled||b.getAttribute('aria-disabled')==='true')return false;
    b.click();return true;
  }
  function quickButton(label){const h=find(state.mode==='maze'?'#world-header':'#quick-towers-header');return [...(h?.querySelectorAll('button')||[])].find(b=>label.test(b.textContent));}
  function quickAction(key){
    if(key==='build'){
      const b=quickButton(/^Build$/);if(b){b.click();return true;}
      const tier=find('#quick-towers-wheel button[aria-pressed="true"]')||find('#quick-towers-wheel button');if(tier){if(find('#quick-towers-structures')?.hidden)tier.click();return true;}return false;
    }
    if(/^t[1-4]$/.test(key)){const b=find('#quick-towers-wheel')?.querySelectorAll('button')[Number(key[1])-1];if(b){b.click();return true;}return false;}
    const label={map:/Map view|Close map|Battle view/,follow:/Follow convoy|Free camera/,speed:/Convoy/,start:/Start escort|Next wave|Wave active|Briefing/}[key];
    const b=label&&quickButton(label);if(b&&!b.disabled){b.click();return true;}return false;
  }
  function notice(text){const n=root.querySelector('#cw-notice');n.textContent=text;n.hidden=false;clearTimeout(n._timer);n._timer=setTimeout(()=>n.hidden=true,2300);}
  async function invoke(key){
    if(state.busy)return;state.actions.push({key,at:Date.now()});if(state.actions.length>40)state.actions.shift();
    try{
      if(key==='close'){collapse();return;}
      if(key==='wheel'){if(state.open){collapse();return;}if(!await leavePanels())return;state.open=true;state.menu=false;state.units=false;show();return;}
      if(key==='menu'){if(state.menu){collapse();return;}if(!await leavePanels())return;collapse();state.menu=true;show();return;}
      if(key==='units'){state.units=!state.units;state.open=true;state.menu=false;state.active=state.units?'units':'';show();return;}
      if(key==='cancel'){game()?.__warzoneCommands?.cancelDemolish?.();game()?.__kalaWarzoneTouch?.releaseAll?.(true);return;}
      collapse();state.active=key;
      if(key==='return'){
        if(find('#leave')){find('#leave').click();return;}
        if(await leavePanels())await game()?.__towersHtml?.back?.();return;
      }
      if((state.mode==='quick'||state.mode==='maze')&&['build','map','follow','speed','start','t1','t2','t3','t4'].includes(key)){quickAction(key);return;}
      if(key==='intelligence'&&!target(key)){game()?.__warzoneIntelligence?.toggle?.();return;}
      if(!clickExisting(key)){notice('This control is not available in this game.');return;}
      if(key==='combat')notice(target('combat')?.getAttribute('aria-pressed')==='true'?'All Combat enabled':'All Combat disabled');
    }catch(e){state.error=String(e);notice('The control could not open. Your game is still available.');}
    finally{update();}
  }
  function panelChrome(doc,id,title,close){
    const p=doc.getElementById(id);if(!p||p.querySelector(':scope > .cw-panelbar'))return;
    const bar=doc.createElement('header');bar.className='cw-panelbar';
    bar.innerHTML='<button type="button" class="cw-parent" aria-label="Back to parent menu">'+img('stack')+'<span></span></button><strong></strong><button type="button" class="cw-panelclose" aria-label="Close '+title+'">'+img('x')+'</button>';
    bar.querySelector('strong').textContent=title;bar.querySelector('.cw-panelclose').onclick=e=>{e.stopPropagation();close();};
    bar.querySelector('.cw-parent').onclick=async e=>{e.stopPropagation();const s=game()?.__warzoneCommands?.report?.();if(id==='wt-command-pages'&&['design','saved'].includes(s?.page)){game().__warzoneCommands.open('factory');return;}await close();state.menu=true;show();};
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
        b.querySelector('.cw-parent span').textContent=['design','saved'].includes(page)?'Manufacturing':'Menu';
      }
      for(const p of doc.querySelectorAll('.cw-panelbar:not(#wt-command-pages > .cw-panelbar) .cw-parent span'))p.textContent='Menu';
    }
  }
  function update(){
    const g=game();if(!g)return;gameWindow=g;g.WarzoneCommandWheel=window.WarzoneCommandWheel;
    const quick=find('#quick-towers-header'), maze=find('#world-header');
    state.mode=maze?.textContent.includes('/15')?'maze':quick?'quick':find('#game-controls')?'multiplayer':'standard';
    const live=Boolean(g.__kalaWarzoneTouch?.report?.().hudVisible||quick||maze||!find('#warzone-command-strip')?.hidden&&g.Module?.calledRun);
    const ended=g.__towersHtml?.isEnded?.()||D.body.dataset.battleEnded==='true';
    root.hidden=!live||ended;D.documentElement.dataset.cwMode=state.mode;
    if(root.hidden){if(state.open||state.menu)collapse();return;}
    style(g.document,true);chrome();
    for(const doc of docs())for(const id of ['blocknight-combat-hud','lab-ops','wt-field-centre','wt-field-toggle']){const e=doc.getElementById(id);if(e)e.style.setProperty('display','none','important');}
    const report=g.__warzoneCommands?.report?.();
    const anyPanel=Boolean(report?.page||report?.buildOpen||g.__blockNightResearch?.report?.().open||find('#warzone-towers-help-overlay:not([hidden])')||g.__warzoneIntelligence?.isOpen?.());
    const helpFrame=find('#warzone-towers-help iframe');
    if(helpFrame?.src){
      const url=new URL(helpFrame.src,location.href);
      if(url.searchParams.get('inGameUi')!=='command-wheel'){url.searchParams.set('inGameUi','command-wheel');helpFrame.src=url.href;}
    }
    for(const row of D.querySelectorAll('.wt-factory-design-row')){
      const label=row.querySelector('.wt-factory-design-copy strong')?.textContent||'';
      const file={'Heavy Gunner Cyborg':'Cyborg Heavy-Gunner.gif','Machinegunner Cyborg':'Machinegun.gif','Flamer Cyborg':'Flamer.gif'}[label];
      const art=row.querySelector('.wt-recipe-art');if(file&&art&&!art.dataset.cwArt){art.innerHTML='<img alt="" src="/warzone/research-icons/'+encodeURIComponent(file)+'">';art.dataset.cwArt='true';}
    }
    if(lastMode!==state.mode){
      const keys=state.mode==='maze'?['build','follow','speed','intelligence','start','menu']:state.mode==='quick'?['build','t1','t2','t3','t4','map']:['build','factory','patrol','units','combat','research'];
      root.querySelector('#cw-sectors').innerHTML=keys.map((k,i)=>button(k).replace('<button ','<button style="--sector:'+i+'" ')).join('');lastMode=state.mode;
    }
    const snapshot=g.__warzoneCommands?.report?.().snapshot, selected=snapshot?.selectedUnits||snapshot?.trucks?.filter(t=>t.selected)||[];
    root.querySelector('#cw-count').textContent=selected.length+' selected';root.querySelector('#cw-badge').textContent=selected.length||'';
    const quickState=g.QuickTowers?.report?.();
    for(const b of root.querySelectorAll('[data-cw]')){
      const key=b.dataset.cw, original=target(key);
      const quickKey=['build','map','follow','speed','start','intelligence'].includes(key)||/^t[1-4]$/.test(key);
      if(['save','rewards','satellite','help','players','queue','music'].includes(key))b.hidden=!original||key==='satellite'&&original.style.display==='none';
      if(['base','stop'].includes(key))b.hidden=!original;
      const disabled=original?original.disabled||original.getAttribute('aria-disabled')==='true':!quickKey&& !['wheel','menu','close','units','return','cancel'].includes(key);
      b.disabled=Boolean(disabled);
      const active=original?.getAttribute('aria-pressed')==='true'||key==='units'&&state.units;
      b.classList.toggle('cw-selected',active);if(['combat','repair','patrol','units'].includes(key))b.setAttribute('aria-pressed',String(active));
      if(key==='repair')b.querySelector('span')&&(b.querySelector('span').textContent='Repair '+(active?'ON':'OFF'));
      if(key==='save'){const txt=original?.getAttribute('data-save-state');b.classList.toggle('cw-selected',txt==='saved');b.setAttribute('aria-label',txt==='saved'?'Game saved':'Save game');}
    }
    const sectors=[...root.querySelectorAll('#cw-sectors button')],idx=sectors.findIndex(b=>b.dataset.cw===state.active);
    const highlight=root.querySelector('#cw-active');highlight.hidden=idx<0;highlight.style.transform='rotate('+idx*60+'deg)';
    const info=find('#wt-ffa-status, #warzone-campaign-status, #mp-header-status'), wave=find('#warzone-towers-wave');
    const match=info?[...info.children].map(e=>e.textContent.trim()).filter(Boolean).join(' · '):wave?.textContent?.trim()||'';
    if(match!==lastStatus){root.querySelector('#cw-match').textContent=match;lastStatus=match;}
    const raw=snapshot?.power??Number(find('#mp-power-value')?.textContent?.replace(/[^\d.-]/g,'')),power=Number(raw);
    const p=root.querySelector('#cw-power');p.hidden=!Number.isFinite(power)||state.mode==='maze'||state.mode==='quick';
    if(!p.hidden&&String(Math.floor(power))!==lastPower){p.querySelector('span').textContent=Math.floor(power).toLocaleString();p.querySelector('progress').value=Math.min(100,Math.max(0,power/50));lastPower=String(Math.floor(power));}
    const touch=g.__kalaWarzoneTouch?.report?.(), demolish=g.__warzoneCommands?.isDemolishing?.(),armed=touch?.autoFight;
    const t=root.querySelector('#cw-target');t.hidden=!demolish&&!armed;
    if(!t.hidden)t.querySelector('span').textContent=demolish?'DEMOLISH · Tap one of your structures':'PATROL · Tap a destination';
    root.querySelector('#cw-flags').hidden=state.mode==='maze'||state.mode==='quick'||anyPanel;
    for(const key of ['combat','repair']){const b=root.querySelector('#cw-flags [data-cw="'+key+'"]');const on=target(key)?.getAttribute('aria-pressed')==='true';if(b)b.textContent=(key==='combat'?'All Combat':'Repair')+' '+(on?'ON':'OFF');}
  }
  function handleBack(){
    if(state.open||state.menu||state.units){collapse();return true;}
    const g=game(),c=g?.__warzoneCommands,tech=g?.__blockNightResearch;
    if((g?.WarzoneMusic||window.WarzoneMusic)?.closeMenu?.())return true;
    if(tech?.report?.().open||tech?.report?.().opening){tech.close();return true;}
    const help=find('#warzone-towers-help-overlay');if(help&&!help.hidden){g?.__kalaWarzoneTouch?.closeHelp?.();return true;}
    if(g?.__warzoneIntelligence?.handleBack?.())return true;
    if(c?.handlePanelBack?.())return true;
    const r=c?.report?.();if(r?.buildOpen||r?.placement||r?.nativeMenu==='build'){c.selectMode();return true;}
    if(c?.isOpen?.()){c.close();return true;}
    return false;
  }
  window.WarzoneCommandWheel={handleBack,invoke,report:()=>({...state,viewport:[innerWidth,innerHeight],game:Boolean(gameWindow)})};
  mount();update();const timer=setInterval(update,200);addEventListener('pagehide',()=>clearInterval(timer),{once:true});
})();
