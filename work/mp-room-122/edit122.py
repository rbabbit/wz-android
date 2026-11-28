from pathlib import Path
import shutil,re,json
R=Path.cwd();A=R/'app/src/main/assets/multiplayer';Q=R/'work/mp-room-122';N=R/'vendor/native-122/source/multiplayer/src';N.mkdir(parents=True,exist_ok=True)
warm=Path('//wsl.localhost/Ubuntu-24.04/home/punkech/wz-mp-070/source/src')
for name in ['multiint.cpp','mobile-map-preview.cpp.inc','mobile-room-native.cpp.inc']:
 if (warm/name).exists():shutil.copy2(warm/name,N/name)
p=N/'mobile-room-native.cpp.inc';s=p.read_text()
anchor='static RoomJson mpRoomPermissions()'
helpers='''static const std::vector<unsigned> mpQuickIds{3,2,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,0,1,21};
static RoomJson mpQuickCatalog() {
    auto rows=RoomJson::array();
    for (size_t i=0;i<mpQuickIds.size();++i) rows.push_back({{"id",mpQuickIds[i]},{"group",i<6?"Requests":i<10?"Notices":"Reactions"},{"text",std::string(to_display_string(static_cast<WzQuickChatMessage>(mpQuickIds[i])))}});
    return rows;
}
static RoomJson mpRoomPositions() {
    auto values=RoomJson::array();
    if (locked.position || NetPlay.players[selectedPlayer].isSpectator) return values;
    values.push_back(NetPlay.players[selectedPlayer].position);
    for (auto i:validPlayerIdxTargetsForPlayerPositionMove(selectedPlayer)) {
        auto position=NetPlay.players[i].position;
        if(position<game.maxPlayers && std::find(values.begin(),values.end(),RoomJson(position))==values.end()) values.push_back(position);
    }
    return values;
}

'''
s=s.replace(anchor,helpers+anchor)
s=s.replace('{"chatMode",chatMode},{"chatMaxBytes",chatMax}', '{"canPosition",mpRoomPositions().size()>1},{"allowedPositions",mpRoomPositions()},{"canQuickChat",true},{"chatMode",chatMode},{"chatMaxBytes",chatMax}')
s=s.replace('{"messages",mpRoomMessages}', '{"quickChat",mpQuickCatalog()},{"messages",mpRoomMessages}')
s=s.replace('} else if (action == "spectator") {','''} else if (action == "position") {
        if (!request.contains("position") || !request["position"].is_number_unsigned()) return reject("Invalid slot");
        auto position=request["position"].get<unsigned>(); auto allowed=mpRoomPositions();
        if (!permissions["canPosition"].get<bool>() || std::find(allowed.begin(),allowed.end(),RoomJson(position))==allowed.end()) return reject("This slot change is unavailable");
        accepted=position==NetPlay.players[selectedPlayer].position || SendPositionRequest(static_cast<UBYTE>(selectedPlayer),static_cast<UBYTE>(position));
    } else if (action == "quickchat") {
        if(!request.contains("message") || !request["message"].is_number_unsigned()) return reject("Invalid quick chat");
        auto id=request["message"].get<unsigned>();
        if(std::find(mpQuickIds.begin(),mpQuickIds.end(),id)==mpQuickIds.end()) return reject("Invalid lobby phrase");
        if(playerSpamMutedUntil(selectedPlayer).has_value()) return reject("Please wait before sending another message");
        sendQuickChat(static_cast<WzQuickChatMessage>(id),selectedPlayer,WzQuickChatTargeting::targetAll()); accepted=true;
    } else if (action == "spectator") {''')
p.write_text(s,newline='\n')
# Existing adapter remains authoritative for generation and native ACKs.
p=A/'native-ui-adapter.js';s=p.read_text().replace("['ready','chat','team','spectator']","['ready','chat','team','spectator','position','quickchat']")
s=s.replace("  roomPending=true;","  for(const key of ['position','message'])if(action===(key==='position'?'position':'quickchat')){if(!Number.isInteger(data[key])||data[key]<0)return Promise.resolve({ok:false,reason:'Invalid room choice.'});request[key]=data[key];}\n  roomPending=true;")
p.write_text(s,newline='\n')
# Keep the established map/options panels and every session-owned identifier.
p=A/'index.html';s=p.read_text();start=s.index(' <header class="mp-room-header">');end=s.index(' <aside id="mp-room-options"',start)
s=s[:start]+''' <section class="mp-room-chat" aria-label="Room chat">
  <div class="mp-room-brand" role="img" aria-label="Strategy by Design — Warzone 2100"></div><h1 id="mp-room-title" hidden>Multiplayer room</h1>
  <form id="mp-room-composer" class="mp-room-composer" hidden><input id="mp-room-chat-input" type="text" maxlength="256" aria-label="Chat message" placeholder="Message the room…" autocomplete="off" enterkeyhint="send"></form>
  <div id="mp-room-chat-log" class="mp-room-chat-log" role="log" aria-live="polite" aria-relevant="additions text" tabindex="0"></div>
  <p id="mp-room-feedback" role="status" aria-live="polite"></p>
 </section>
 <nav class="mp-room-controls" aria-label="Room controls">
  <div class="mp-room-map-heading"><span id="mp-room-map"></span><span id="mp-room-capacity"></span></div>
  <button id="mp-room-map-toggle" type="button" aria-expanded="false" aria-controls="mp-room-map-preview">Map</button>
  <button id="mp-room-options-toggle" type="button" aria-expanded="false" aria-controls="mp-room-options">Match options</button>
  <label>Team<select id="mp-room-team" aria-label="Your team"></select></label>
  <label>Slot<select id="mp-room-position" aria-label="Your slot"></select></label>
  <button id="mp-room-spectate" type="button" aria-pressed="false">Spectate</button>
  <div class="mp-room-chat-actions"><button id="mp-room-chat-toggle" type="button" aria-expanded="false">Chat</button><button id="mp-room-chat-send" form="mp-room-composer" type="submit">Send</button></div>
  <button id="mp-room-quick-toggle" type="button" aria-expanded="false">＋ Quick Chat</button>
  <button id="mp-room-ready" type="button" aria-pressed="false">Ready</button>
  <button id="room-leave" type="button">Leave</button><span id="mp-room-ready-note" hidden></span>
 </nav>
 <section class="mp-room-roster" aria-label="Player list"><button id="mp-room-roster-toggle" type="button" aria-expanded="true"><span id="mp-room-counts">Players</span><span>⌄</span></button><span id="mp-room-spectators" class="mp-room-roster-summary"></span><div id="mp-room-players" class="mp-room-players" tabindex="0"></div><small class="mp-room-legend">+ Waiting · − Spectating</small></section>
 <aside id="mp-room-quick" hidden aria-label="Quick Chat"><header><b>Quick Chat</b><button id="mp-room-quick-close" type="button" aria-label="Close Quick Chat">×</button></header><div class="mp-room-quick-tabs"></div><div class="mp-room-quick-list"></div></aside>
'''+s[end:];p.write_text(s,newline='\n')
p=A/'room-ui.js';s=p.read_text();s=s.replace(" const chatRows=new Map();"," let art=-1,quickGroup='Requests';\n const chatRows=new Map();")
s=s.replace('team:p?.team','team:p?.team,position:p?.position')
s=s.replace("request.action==='spectator'?s.spectator===request.spectator:false","request.action==='position'?s.position===request.position:request.action==='spectator'?s.spectator===request.spectator:false")
s=s.replace("if(action==='chat'&&!", "if(action==='position'&&p.canPosition!==true)return'The host has locked slot changes.';if(action==='quickchat'&&p.canQuickChat!==true)return'Quick Chat is unavailable.';if(action==='chat'&&!")
s=s.replace("if(action==='chat'){","if(action==='chat'||action==='quickchat'){")
s=s.replace("if($('mp-room-chat-input').value===mine.text)","if(action==='chat'&&$('mp-room-chat-input').value===mine.text)")
a=s.index('   const name=node(',s.index(' function renderPlayers()'));b=s.index('   fragment.append(row);',a)
s=s[:a]+'''   const status=p.spectator?'Spectating':p.downloading?'Downloading':p.ready||!p.allocated?'Ready':'Waiting';
   row.title=text(p.name,128)+' · '+status+(p.host?' · Host':'');
   row.setAttribute('aria-label',row.title);
   row.append(node('span','mp-room-player-name',text(p.name||'Player',128)),node('span','mp-room-player-status',(p.spectator?'': '('+teamLabel(p.team)+')')+(p.spectator?'−':p.downloading?'…':p.ready||!p.allocated?'✓':'+')));
   if(p.host||p.id===snapshot.hostPlayer)row.append(node('small','mp-room-host','Host'));
'''+s[b:]
s=s.replace("  ready.disabled=busy||p.canReady!==true||s.downloading;", "  const full=snapshot.players.filter(x=>occupied(x)&&!x.spectator).length>=snapshot.maxPlayers;ready.classList.toggle('available',p.canReady===true&&(full||s.ready));ready.disabled=busy||p.canReady!==true||s.downloading||(!s.ready&&!full);")
s=s.replace("  const chatBlocked=",'''  const position=$('mp-room-position'),positions=Array.isArray(p.allowedPositions)?p.allowedPositions:[];
  const pk=JSON.stringify([positions,s.position]);if(position.dataset.options!==pk){position.dataset.options=pk;position.replaceChildren();for(const value of [...new Set([s.position,...positions])].filter(Number.isInteger).sort((a,b)=>a-b)){const opt=node('option','',String(value+1));opt.value=value;position.append(opt);}}position.value=String(s.position);position.disabled=busy||p.canPosition!==true;
  $('mp-room-quick-toggle').disabled=busy||p.canQuickChat!==true;
  const chatBlocked=''')
s=s.replace("$('mp-room-chat-input').disabled=chatBlocked;", "$('mp-room-chat-toggle').disabled=chatBlocked;$('mp-room-chat-input').disabled=chatBlocked;")
s=s.replace("  $('mp-room-map').title=", "  $('mp-room-capacity').textContent=' ['+max+'P]';\n  $('mp-room-map').title=")
s=s.replace("nativeViewport=null;lastViewportRevision=-1;chatFocused=false;", "chooseArt();closeQuick();$('mp-room-composer').hidden=true;nativeViewport=null;lastViewportRevision=-1;chatFocused=false;",1)
s=s.replace("!$('mp-room-options').hidden||!$('mp-room-map-preview').hidden,", "!$('mp-room-options').hidden||!$('mp-room-map-preview').hidden||!$('mp-room-quick').hidden||!$('mp-room-composer').hidden,")
s=s.replace("function handleBack(expectedGeneration){", "function handleBack(expectedGeneration){")
needle="if(!$('mp-room-map-preview').hidden)"
idx=s.index(needle,s.index('function handleBack'))
s=s[:idx]+"if(!$('mp-room-quick').hidden){closeQuick();return true;}if(!$('mp-room-composer').hidden){$('mp-room-composer').hidden=true;$('mp-room-chat-toggle').setAttribute('aria-expanded','false');publishBackState();return true;}"+s[idx:]
s=s.replace('mapOpen:!',"art,composerOpen:!$('mp-room-composer').hidden,quickOpen:!$('mp-room-quick').hidden,mapOpen:!")
idx=s.index(" $('mp-room-ready').addEventListener")
s=s[:idx]+''' function chooseArt(){let last=-1;try{last=Number(localStorage.getItem('mp-room-art')??-1);}catch{}art=(last+1+Math.floor(Math.random()*4))%5;try{localStorage.setItem('mp-room-art',String(art));}catch{}root.style.setProperty('--mp-room-art',`url("room-art/art-${art+1}.png")`);}
 function closeQuick(){$('mp-room-quick').hidden=true;$('mp-room-quick-toggle').setAttribute('aria-expanded','false');publishBackState();}
 function renderQuick(){const panel=$('mp-room-quick'),tabs=panel.querySelector('.mp-room-quick-tabs'),list=panel.querySelector('.mp-room-quick-list');tabs.replaceChildren();list.replaceChildren();for(const group of ['Requests','Notices','Reactions']){const b=node('button','',group);b.type='button';b.setAttribute('aria-pressed',String(group===quickGroup));b.onclick=()=>{quickGroup=group;renderQuick();};tabs.append(b);}for(const item of snapshot?.quickChat||[]){if(item.group!==quickGroup)continue;const b=node('button','',item.text);b.type='button';b.onclick=async()=>{if(await request('quickchat',{message:item.id}))closeQuick();};list.append(b);}}
 $('mp-room-quick-toggle').onclick=()=>{const panel=$('mp-room-quick');panel.hidden=!panel.hidden;renderQuick();$('mp-room-quick-toggle').setAttribute('aria-expanded',String(!panel.hidden));publishBackState();};$('mp-room-quick-close').onclick=closeQuick;
 $('mp-room-chat-toggle').onclick=()=>{const form=$('mp-room-composer');form.hidden=!form.hidden;$('mp-room-chat-toggle').setAttribute('aria-expanded',String(!form.hidden));if(!form.hidden)$('mp-room-chat-input').focus();else $('mp-room-chat-input').blur();publishBackState();};
 $('mp-room-position').onchange=e=>request('position',{position:Number(e.target.value)});
 $('mp-room-roster-toggle').onclick=()=>{const list=$('mp-room-players');list.hidden=!list.hidden;$('mp-room-roster-toggle').setAttribute('aria-expanded',String(!list.hidden));};
'''+s[idx:]
s=s.replace('closeOptions();closeMap();document.documentElement','closeOptions();closeMap();closeQuick();document.documentElement')
p.write_text(s,newline='\n')
(A/'room-ui.css').write_text('''/* Scoped waiting room: chat owns the available phone viewport. */
html.mp-room-open,body.mp-room-open{overflow:hidden!important}
#mp-room[hidden],#mp-room [hidden]{display:none!important}
#mp-room{position:fixed;inset:0;z-index:150;background:#26271b;color:#29291d;display:grid;grid-template-columns:minmax(0,1fr) clamp(118px,14vw,168px) clamp(112px,14vw,168px);gap:5px;padding:5px;box-sizing:border-box;font:16px Arial,sans-serif;isolation:isolate}
#mp-room *{box-sizing:border-box}#mp-room button,#mp-room select,#mp-room input{font:inherit;touch-action:manipulation}
#mp-room button,#mp-room-controls select{cursor:pointer}#mp-room button:disabled,#mp-room select:disabled{cursor:default;opacity:.55}
#mp-room button,#mp-room .mp-room-controls label{border:1px solid #8e784b;border-radius:6px;background:#e5c691;box-shadow:inset 0 1px #fff6,0 1px 2px #0008;color:#252619;min-height:40px;padding:7px 6px;font-weight:700}
#mp-room button:active,#mp-room .mp-room-pressing{filter:brightness(.86);transform:translateY(1px)}#mp-room button:focus-visible,#mp-room input:focus-visible,#mp-room select:focus-visible{outline:2px solid #cc8d24;outline-offset:-2px}
.mp-room-chat,.mp-room-roster{min-height:0;min-width:0;border:1px solid #8b7447;border-radius:8px;background:#ead0a8;overflow:hidden;position:relative}
.mp-room-chat{display:flex;flex-direction:column;padding:8px 12px}.mp-room-chat:before{content:"";position:absolute;inset:0;background-image:var(--mp-room-art);background-size:cover;background-position:center;opacity:.12;z-index:-1}.mp-room-chat{background:#eed9b6;z-index:0}.mp-room-brand{flex:none;height:27px;width:min(340px,70%);background:#292b20 url('/warzone/ui/command-wheel-brand.png') center/100% auto no-repeat;border-radius:3px;margin-bottom:6px}
.mp-room-chat-log{flex:1;min-height:0;overflow:auto;overscroll-behavior:contain;touch-action:pan-y;overflow-wrap:anywhere;line-height:1.42;padding:2px 0 8px}.mp-room-message{margin:0 0 7px}.mp-room-message b{margin-right:7px;color:#343e22}.mp-room-message b:after{content:':'}.mp-room-message.system{color:#5e5947;font-size:.92em}.mp-room-message.local b{color:#386142}.mp-room-chat-empty{color:#6e6650}.mp-room-composer{flex:none;margin:0 0 8px}.mp-room-composer input{width:100%;min-height:44px;background:#fff4dc;color:#222;border:1px solid #8e784b;border-radius:5px;padding:8px}
.mp-room-controls{min-width:0;min-height:0;overflow:auto;display:flex;flex-direction:column;gap:6px;padding:5px 4px;background:#333622;border:1px solid #827345;border-radius:7px;touch-action:pan-y}.mp-room-controls>*{flex-shrink:0}.mp-room-map-heading{display:flex;align-items:center;white-space:nowrap;min-height:31px;color:#f0dec0;font-weight:bold;font-size:17px;padding:0 3px}.mp-room-map-heading #mp-room-map{min-width:0;overflow:hidden;text-overflow:ellipsis}.mp-room-controls label{display:flex;align-items:center;justify-content:space-between;gap:3px}.mp-room-controls select{min-width:40px;max-width:70%;border:0;background:transparent;color:inherit;padding:3px}.mp-room-chat-actions{display:grid;grid-template-columns:1fr 1fr;gap:5px}#mp-room-ready.available{background:#7b9c59;color:#152612}#mp-room-quick-toggle{background:#d7b463}
.mp-room-roster{display:flex;flex-direction:column;padding:5px}.mp-room-roster #mp-room-roster-toggle{display:flex;justify-content:space-between;gap:3px;width:100%;font-size:14px}.mp-room-roster-summary{font-size:12px;margin:5px 2px;color:#665b42}.mp-room-players{overflow:auto;min-height:0;flex:1;touch-action:pan-y;overscroll-behavior:contain}.mp-room-player{display:flex;flex-wrap:wrap;gap:2px;min-height:42px;align-items:center;padding:7px 3px;border-bottom:1px solid #b69a6a;font-size:14px}.mp-room-player.local{color:#3e612f}.mp-room-player-name{min-width:0;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:bold}.mp-room-player-status{flex:none;font-weight:bold}.mp-room-host{width:100%;font-size:11px}.mp-room-legend{font-size:10px;padding:5px 0;color:#665b42}#mp-room-feedback{margin:0;max-height:3em;overflow:auto;font-size:12px;color:#783d22}
#mp-room-quick,#mp-room-options,#mp-room-map-preview{position:absolute;right:calc(clamp(118px,14vw,168px) + clamp(112px,14vw,168px) + 16px);bottom:12px;width:min(350px,calc(100% - 260px));max-height:80%;overflow:auto;z-index:3;background:#e6cda3;color:#29291d;border:2px solid #7c704b;border-radius:8px;padding:9px;box-shadow:0 4px 12px #0007;touch-action:pan-y}
#mp-room aside header{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:7px}#mp-room aside h2{font-size:18px;margin:0;overflow-wrap:anywhere}.mp-room-quick-tabs{display:flex;gap:3px;margin-bottom:6px}#mp-room .mp-room-quick-tabs button{font-size:12px;flex:1;padding:4px}#mp-room .mp-room-quick-tabs button[aria-pressed=true]{background:#b7a069}.mp-room-quick-list{display:flex;flex-direction:column;gap:4px}.mp-room-quick-list button{text-align:left;font-weight:400!important;font-size:14px!important}#mp-room-options dl{margin:0}#mp-room-options dl>div{display:flex;justify-content:space-between;gap:10px;padding:7px 0;border-top:1px solid #b59c75}#mp-room-options dd{margin:0;text-align:right}#mp-room-map-canvas{display:block;max-width:100%;max-height:55vh;margin:auto;image-rendering:pixelated}
@media(max-height:360px){#mp-room{font-size:14px}.mp-room-controls{gap:4px}.mp-room-brand{height:23px}.mp-room-chat{padding:5px 8px}#mp-room-quick,#mp-room-options,#mp-room-map-preview{max-height:95%;bottom:5px}} 
''',newline='\n')
art=A/'room-art';art.mkdir(exist_ok=True)
for i in range(1,6):shutil.copy2(R/f'work/mp-waiting-room-design-20261128/real-art-choices/art-{i}.png',art/f'art-{i}.png')
shutil.copy2(R/'work/mp-waiting-room-design-20261128/real-art-choices/CREDITS.md',art/'CREDITS.md')
p=R/'app/build.gradle.kts';s=p.read_text();s=s.replace('0.99.121','0.99.122').replace('95000221','95000222');p.write_text(s,newline='\n')
print('Edited isolated MP room assets/native source and version122')
