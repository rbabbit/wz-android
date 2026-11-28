from pathlib import Path
R=Path.cwd();A=R/'app/src/main/assets';Q=R/'work/mp-slots-125'
p=A/'multiplayer/index.html';s=p.read_text();old='''  <div class="mp-room-select-actions"><label><span class="sr-only">Team</span><select id="mp-room-team" aria-label="Your team"></select></label>
  <label><span class="sr-only">Slot</span><select id="mp-room-position" aria-label="Your slot"></select></label></div>''';assert old in s
s=s.replace(old,'''  <section class="mp-room-slot-control" aria-labelledby="mp-room-slots-label"><span id="mp-room-slots-label">Slots</span><button id="mp-room-position" type="button" aria-label="Choose slot" aria-haspopup="dialog" aria-expanded="false" aria-controls="mp-room-slots"><span id="mp-room-position-label">Slot —</span><img src="/warzone/ui/icons/caret-down.svg" alt=""></button></section>''')
anchor=' <aside id="mp-room-quick"';assert anchor in s
s=s.replace(anchor,''' <aside id="mp-room-slots" hidden role="dialog" aria-modal="false" aria-labelledby="mp-room-slots-title"><header><h2 id="mp-room-slots-title">Slots</h2><button id="mp-room-slots-close" type="button" aria-label="Close slots">×</button></header><div id="mp-room-slot-list" role="listbox" aria-label="Available slots"></div></aside>
'''+anchor);p.write_text(s)
p=A/'multiplayer/room-ui.js';s=p.read_text()
start=s.index("  const s=localState(),p=snapshot.permissions,busy=Boolean(pending),team=");end=s.index('  const full=',start)
s=s[:start]+"  const s=localState(),p=snapshot.permissions,busy=Boolean(pending),ready=$('mp-room-ready'),spectate=$('mp-room-spectate');\n"+s[end:]
start=s.index("  const position=$('mp-room-position'),positions=");end=s.index("  $('mp-room-quick-toggle').disabled",start)
s=s[:start]+'''  const position=$('mp-room-position'),positions=slotPositions();
  const canMove=p.canPosition===true&&positions.some(value=>value!==s.position);
  position.disabled=busy||!canMove;
  $('mp-room-position-label').textContent=pending?.action==='position'?'Moving…':Number.isInteger(s.position)?'Slot '+(s.position+1):'Slot —';
  position.setAttribute('aria-label',Number.isInteger(s.position)?'Slots, current Slot '+(s.position+1):'Slots');
  position.title=canMove?'Choose your slot':'The host has not enabled slot movement.';
  if(!canMove&&!$('mp-room-slots').hidden)closeSlots();
  renderSlots();
'''+s[end:]
anchor=' function renderActions(){';assert anchor in s
s=s.replace(anchor,''' function slotPositions(){
  return [...new Set([localState().position,...(Array.isArray(snapshot?.permissions.allowedPositions)?snapshot.permissions.allowedPositions:[])])].filter(value=>Number.isInteger(value)&&value>=0&&value<snapshot.maxPlayers).sort((a,b)=>a-b);
 }
 function closeSlots(focus=false){
  $('mp-room-slots').hidden=true;$('mp-room-position').setAttribute('aria-expanded','false');publishBackState();
  if(focus&&!$('mp-room-position').disabled)$('mp-room-position').focus({preventScroll:true});
 }
 function renderSlots(){
  if(!snapshot)return;const list=$('mp-room-slot-list'),current=localState().position,allowed=snapshot.permissions.allowedPositions||[];
  const key=JSON.stringify([slotPositions(),current,Boolean(pending),snapshot.permissions.canPosition,allowed]);if(list.dataset.options===key)return;
  const scroll=list.scrollTop,focused=document.activeElement?.dataset?.slot;list.dataset.options=key;list.replaceChildren();
  for(const value of slotPositions()){
   const button=node('button','mp-room-slot-choice','Slot '+(value+1));button.type='button';button.dataset.slot=String(value);button.setAttribute('role','option');button.setAttribute('aria-selected',String(value===current));
   button.disabled=Boolean(pending)||snapshot.permissions.canPosition!==true||(!allowed.includes(value)&&value!==current);list.append(button);
  }
  list.scrollTop=scroll;if(focused!==undefined&&!$('mp-room-slots').hidden)list.querySelector('[data-slot="'+focused+'"]')?.focus({preventScroll:true});
 }
'''+anchor)
s=s.replace("chooseArt();closeQuick();", "chooseArt();closeQuick();closeSlots();")
s=s.replace("closeOptions();closeMap();closeQuick();document.documentElement", "closeOptions();closeMap();closeQuick();closeSlots();document.documentElement")
s=s.replace("visible,!$('mp-room-options').hidden", "visible,!$('mp-room-slots').hidden||!$('mp-room-options').hidden")
s=s.replace("if(!$('mp-room-quick').hidden){closeQuick();return true;}","if(!$('mp-room-slots').hidden){closeSlots(true);return true;}if(!$('mp-room-quick').hidden){closeQuick();return true;}")
s=s.replace("$('mp-room-position').onchange=e=>request('position',{position:Number(e.target.value)});",'''$('mp-room-position').onclick=()=>{if($('mp-room-position').disabled)return;const opening=$('mp-room-slots').hidden;closeQuick();closeOptions();closeMap();$('mp-room-slots').hidden=!opening;$('mp-room-position').setAttribute('aria-expanded',String(opening));renderSlots();publishBackState();if(opening){const current=$('mp-room-slot-list').querySelector('[aria-selected="true"]');current?.focus({preventScroll:true});current?.scrollIntoView({block:'nearest'});}};
 $('mp-room-slots-close').onclick=()=>closeSlots(true);
 $('mp-room-slot-list').addEventListener('click',event=>{const choice=event.target.closest('button[data-slot]');if(!choice||choice.disabled)return;const value=Number(choice.dataset.slot);if(!slotPositions().includes(value))return;closeSlots(true);if(value!==localState().position)request('position',{position:value});});
 $('mp-room-slot-list').addEventListener('keydown',event=>{const buttons=[...$('mp-room-slot-list').querySelectorAll('button:not(:disabled)')];let index=buttons.indexOf(document.activeElement);if(event.key==='ArrowDown')index=Math.min(buttons.length-1,index+1);else if(event.key==='ArrowUp')index=Math.max(0,index-1);else if(event.key==='Home')index=0;else if(event.key==='End')index=buttons.length-1;else return;event.preventDefault();buttons[index]?.focus();});
 root.addEventListener('click',event=>{if(!$('mp-room-slots').hidden&&!event.target.closest('#mp-room-slots,#mp-room-position'))closeSlots();});''')
old="$('mp-room-team').addEventListener('change',event=>{const team=Number(event.target.value);if(Number.isInteger(team)&&team!==localState().team)request('team',{team});renderActions();});";assert old in s;s=s.replace(old,'')
s=s.replace("$('mp-room-quick-toggle').onclick=()=>{const panel=", "$('mp-room-quick-toggle').onclick=()=>{closeSlots();const panel=")
s=s.replace("()=>{closeMap();const box=$('mp-room-options')", "()=>{closeSlots();closeMap();const box=$('mp-room-options')")
s=s.replace("()=>{closeOptions();const box=$('mp-room-map-preview')", "()=>{closeSlots();closeOptions();const box=$('mp-room-map-preview')")
s=s.replace("quickOpen:!$('mp-room-quick').hidden,", "quickOpen:!$('mp-room-quick').hidden,slotsOpen:!$('mp-room-slots').hidden,")
p.write_text(s)
p=A/'multiplayer/room-ui.css';s=p.read_text();s+='''
/* MP125: readable paper controls, with no decorative accent stripe beneath text. */
#mp-room button{border:1px solid #9b8354;border-image:none;border-radius:4px;background:#ead7b7 url('/warzone/ui/war-table-paper.png') center/cover no-repeat;padding:5px 7px;line-height:1.2}
#mp-room #mp-room-quick-toggle,#mp-room .mp-room-quick-tabs button[aria-pressed=true]{box-shadow:none!important}
#mp-room .mp-room-quick-tabs button[aria-pressed=true]{background-color:#c9bd9c;outline:1px solid #776540;outline-offset:-1px}
.mp-room-slot-control{display:flex;flex-direction:column;min-width:0;gap:3px;color:#f1e7cc;font:13px Oswald,sans-serif}
#mp-room .mp-room-slot-control #mp-room-position{display:flex;justify-content:space-between;align-items:center;gap:4px;min-width:0;min-height:34px;width:100%;color:#27251b;text-align:left}
#mp-room-position-label{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#mp-room-position img{width:13px;height:13px;flex:none}
#mp-room-slots{position:absolute;right:calc(var(--mp-tools) + var(--mp-roster) + 14px);top:74px;bottom:auto;width:190px;max-width:calc(100% - var(--mp-tools) - var(--mp-roster) - 28px);max-height:calc(100% - 88px);z-index:5;display:flex;flex-direction:column;min-height:0;overflow:hidden;border:8px solid transparent;border-image:url('/warzone/ui/war-table-paper.png') 145 fill stretch;padding:6px;background:transparent;box-shadow:0 3px 8px #0005}
#mp-room #mp-room-slots header{flex:none;margin-bottom:4px}
#mp-room-slot-list{overflow-y:auto;overscroll-behavior:contain;touch-action:pan-y;min-height:0;scrollbar-width:thin}
#mp-room #mp-room-slot-list button{display:block;width:100%;text-align:left;border:0;border-bottom:1px solid #bda578;border-radius:0;min-height:36px;background:none;font:15px Oswald,sans-serif;padding:7px 8px}
#mp-room #mp-room-slot-list button[aria-selected=true]{background:#c7b993;outline:1px solid #776540;outline-offset:-1px}
@media(max-height:400px){#mp-room-slots{top:56px;max-height:calc(100% - 68px);width:160px}.mp-room-slot-control{font-size:12px;gap:2px}}
''';p.write_text(s)
p=R/'app/build.gradle.kts';s=p.read_text().replace('0.99.124','0.99.125').replace('95_000_224','95_000_225');p.write_text(s)
s=(R/'work/mp-polish-124/build124.py').read_text().replace('0.99.123-Maze-Intelligence-Fix','0.99.124-Multiplayer-Polish');(Q/'build125.py').write_text(s)
s=(R/'work/mp-polish-124/install124.py').read_text().replace('mp-polish-124','mp-slots-125').replace('final124','final125');(Q/'install125.py').write_text(s)
print('Slots control and themed popup implemented; native requests preserved')
