/* Shared one-shot combat-group selection, using the existing native input fence. */
(() => {
  'use strict';
  if (window.WarzoneUnitSelection) return;
  const host=window.parent?.WarzoneHost?window.parent:window,doc=host.document;
  let row=null,busy=false,last=null,disposed=false;
  const touch=()=>window.__kalaWarzoneTouch;
  const pages=()=>window.__warzoneCommands;
  const text=s=>(host.WarzoneI18n||window.WarzoneI18n)?.text?.(s)||s;
  function allowed() {
    const mp=window.PcMultiplayerState;
    return touch()?.report?.().hudVisible===true && typeof touch()?.selectCombatGroup==='function'
      && !doc.hidden&&!document.hidden&&!mp?.spectator&&mp?.canIssueOrders!==false&&!mp?.nativeMenuOpen
      && !window.__towersHtml?.isEnded?.()&&!pages()?.isOpen?.()&&!pages()?.isPlacement?.()
      && !pages()?.report?.().buildOpen&&!pages()?.nativeMenuOpen?.()&&!window.__blockNightResearch?.report?.().open
      && !window.__warzoneIntelligence?.isOpen?.()&&!host.TowersStatus?.report?.().open
      && !doc.querySelector('#warzone-towers-help:not([hidden]),#warzone-towers-help-overlay:not([hidden]),#wt-map-music-menu:not([hidden])');
  }
  function active(kind) {
    const ids=pages()?.report?.().snapshot?.selectedUnits?.map(d=>d.id)||[];
    return last?.kind===kind&&ids.length>0&&ids.length===last.ids.length&&ids.every(id=>last.ids.includes(id));
  }
  async function select(kind) {
    if(!['tanks','borgs'].includes(kind)||busy||!allowed())return false;
    busy=true;last=null;paint();
    try {
      const result=await touch().selectCombatGroup(kind);
      if(disposed||result?.ok!==true)return false;
      last={kind,ids:result.selectedIds};await pages()?.send?.('state');return true;
    } finally {busy=false;paint();}
  }
  function paint() {
    if(disposed||!doc.body)return;
    if(!row){
      row=doc.createElement('div');row.id='wt-combat-groups';row.hidden=true;
      row.innerHTML='<button type="button" data-unit-group="tanks" aria-label="Select all Land Combat Units">ALL TANKS</button><button type="button" data-unit-group="borgs" aria-label="Select all Combat Cyborgs">ALL BORGS</button>';
      const style=doc.createElement('style');style.textContent='#wt-combat-groups{position:fixed;left:250px;bottom:68px;display:flex;gap:6px;z-index:100021;pointer-events:auto}#wt-combat-groups[hidden]{display:none!important}#wt-combat-groups button{min-height:32px;padding:5px 9px;border:1px solid #777;border-radius:6px;background:#15191cf5;color:#f4f4f4;font:500 13px/1.2 Oswald,Towers,sans-serif;touch-action:manipulation}#wt-combat-groups button[aria-pressed=true]{border-color:#ffad00;color:#ffad00;background:#352408}#wt-combat-groups button:disabled{opacity:.5}html[data-command-ui=wheel] #cw-flags #wt-combat-groups{position:static;display:contents}';doc.head.appendChild(style);doc.body.appendChild(row);
      for(const b of row.querySelectorAll('button'))b.onclick=e=>{e.preventDefault();e.stopPropagation();void select(b.dataset.unitGroup);};
      row.addEventListener('pointerdown',e=>e.stopPropagation());row.addEventListener('pointerup',e=>e.stopPropagation());
    }
    const flags=doc.getElementById('cw-flags');
    if(flags&&row.parentElement!==flags)flags.appendChild(row);
    if(!flags){row.style.left='8px';row.style.bottom='68px';}
    row.hidden=!allowed();
    for(const b of row.querySelectorAll('button')){b.textContent=text(b.dataset.unitGroup==='tanks'?'All Tanks':'All Borgs');b.disabled=busy;const selected=active(b.dataset.unitGroup);b.setAttribute('aria-pressed',String(selected));b.classList.toggle('cw-selected',selected);}
  }
  const timer=setInterval(paint,200);
  window.addEventListener('pagehide',()=>{disposed=true;clearInterval(timer);row?.remove();},{once:true});
  window.WarzoneUnitSelection={select,paint,report:()=>({busy,last,visible:!!row&&!row.hidden})};
})();
