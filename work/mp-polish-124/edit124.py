from pathlib import Path
R=Path.cwd();A=R/'app/src/main/assets';J=R/'app/src/main/java/com/rbabbit/blocknight/warzone'
def edit(p,a,b):
 s=p.read_text(encoding='utf8');assert a in s,(p,a[:90]);p.write_text(s.replace(a,b),encoding='utf8')
edit(J/'MultiplayerActivity.java','public void refresh() { landingCall("resume()"); }','public void refresh() { landingCall("refresh()"); }')
edit(A/'multiplayer/native-landing.js','  setHideEmpty(value)',"  refresh(){if(globalThis.PcMultiplayerSession?.active)return false;return globalThis.refreshPcLobby?.();},\n  setHideEmpty(value)")
edit(A/'multiplayer/lobby-ui.js','.filter(({ game }) => !filterEmpty || game.players.current !== 0)','.filter(({ game }) => !filterEmpty || Number.isInteger(game.players.current) && game.players.current > 0)')
edit(J/'MultiplayerLobbyModel.java','hideEmpty && Integer.valueOf(0).equals(room.current)','hideEmpty && (room.current == null || room.current <= 0)')
edit(A/'multiplayer/lobby-ui.js',"const retry=globalThis.PcNativeLobby ? 'reopen the lobby' : 'Refresh';","const retry='Refresh';")
edit(A/'multiplayer/lobby-ui.js',"return globalThis.PcNativeLobby ? 'Public rooms timed out. Reopen the lobby to try again.' : 'Public rooms timed out. Refresh to try again.';","return 'Public rooms timed out. Refresh to try again.';")
edit(A/'multiplayer/lobby-ui.js','{ signal:controller.signal,headers: {',"{ cache:'no-store',signal:controller.signal,headers: {")
edit(A/'multiplayer/lobby-ui.js','snapshot, resume,','snapshot, resume,') # intentional stable API
edit(J/'MultiplayerLobbyView.java','private final EditText name;','private Button refresh;\n    private final EditText name;')
edit(J/'MultiplayerLobbyView.java','Button refresh=scene.button("REFRESH",false,actions::refresh);','refresh=scene.button("REFRESH",false,actions::refresh);')
edit(J/'MultiplayerLobbyView.java','scene.page(scene.split(photo,scene.panel(roomsPanel,null),.18f,.18f),profile,hide,refresh);','''scene.page(scene.split(photo,scene.panel(roomsPanel,null),.18f,.18f));
        // Public browser tools belong on the footer, preserving the actual handlers.
        scene.text(label,10,true);label.setText("Player name\\n12 max");
        name.setTextSize(15);name.getLayoutParams().width=dp(112);name.getLayoutParams().height=dp(28);
        suffix.setTextSize(15);suffix.getLayoutParams().height=dp(28);
        label.getLayoutParams().height=dp(28);field.getLayoutParams().height=dp(28);
        profile.setLayoutParams(new ViewGroup.LayoutParams(dp(250),dp(28)));
        hide.setTextSize(12);hide.setMinHeight(0);hide.setLayoutParams(new ViewGroup.LayoutParams(dp(112),dp(28)));
        scene.footerActionsWide(profile,hide,refresh);''')
edit(J/'MultiplayerLobbyView.java','hide.setEnabled(ready&&!busy);name.setEnabled(!busy);','hide.setEnabled(ready&&!busy);name.setEnabled(!busy);if(refresh!=null){refresh.setEnabled(ready&&!loading&&!busy);refresh.setText(loading?"LOADING…":"REFRESH");}')
edit(J/'WarTableScene.java','private FooterRow footerActions;','private FooterRow footerActions;\n    private boolean wideFooter;')
edit(J/'WarTableScene.java','    View controls(View...values)', '    void footerActionsWide(View...values){wideFooter=true;footerActions(values);}\n    View controls(View...values)')
edit(J/'WarTableScene.java','Math.round(safeW*.48f)','Math.round(safeW*(wideFooter?.86f:.48f))')
edit(J/'WarTableScene.java',':dp(100);',':(v.getLayoutParams()!=null&&v.getLayoutParams().width>0?v.getLayoutParams().width:dp(100));')
edit(A/'warzone/ui/command-wheel.js',"state.mode==='campaign'||state.mode==='skirmish'||waveCommands()","state.mode==='campaign'||state.mode==='skirmish'||state.mode==='multiplayer'||waveCommands()")
edit(A/'warzone/ui/command-wheel.js',"const ended=g.__towersHtml?.isEnded?.()||D.body.dataset.battleEnded==='true';","const ended=(state.mode!=='multiplayer'&&g.__towersHtml?.isEnded?.())||D.body.dataset.battleEnded==='true';")
edit(A/'warzone/ui/command-wheel.js',"const live=Boolean(g.__kalaWarzoneTouch?.report?.().hudVisible||quick||maze||!find('#warzone-command-strip')?.hidden&&g.Module?.calledRun);","const live=state.mode==='multiplayer'?window.PcMultiplayerSession?.phase==='game':Boolean(g.__kalaWarzoneTouch?.report?.().hudVisible||quick||maze||!find('#warzone-command-strip')?.hidden&&g.Module?.calledRun);")
edit(A/'warzone/ui/command-wheel.js',"const keys=fullCommands()?", "if(state.mode==='multiplayer')menuKeys.push('return');\n    const keys=fullCommands()?")
edit(A/'warzone/ui/command-wheel.js',"const match=info?", "const mpRoom=window.PcMultiplayerSession?.roomSummary?.();\n    const match=state.mode==='multiplayer'&&mpRoom?.mapName?mpRoom.mapName+' ['+mpRoom.maxPlayers+'P]':info?")
edit(A/'multiplayer/session.js',' session.report=()=>',' session.roomSummary=()=>roomSnapshot?{mapName:roomSnapshot.mapName,maxPlayers:roomSnapshot.maxPlayers}:null;\n session.report=()=>')
edit(A/'warzone/ui/command-wheel.css',"border:14px solid transparent;border-image:url('/warzone/ui/command-wheel-radar-frame.png') 125 stretch;","border:0;background:none;")
# Keep N at the native radar edge; never render a second upright radar container.
edit(A/'warzone/ui/command-wheel.js',"box.style.left=(rect.left-9)+'px';box.style.top=(rect.top-9)+'px';box.style.width=(rect.width+18)+'px';box.style.height=(rect.height+18)+'px';","box.style.left=rect.left+'px';box.style.top=rect.top+'px';box.style.width=rect.width+'px';box.style.height=rect.height+'px';")
edit(A/'warzone/ui/command-wheel.css','top:-29px;width:36px;height:36px;','top:-23px;width:28px;height:28px;')
edit(A/'warzone/ui/command-wheel.css','#cw-match{position:absolute;left:55%;', '#cw-match{position:absolute;left:55%;')
with (A/'warzone/ui/command-wheel.css').open('a') as f:f.write('\n/* MP shares Campaign commands, with the map beside the wordmark. */\nhtml[data-command-ui=wheel][data-cw-mode=multiplayer] #cw-match{position:static;transform:none;max-width:45vw;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:0}\n')
p=A/'multiplayer/index.html';s=p.read_text()
s=s.replace('<div class="mp-room-brand" role="img" aria-label="Strategy by Design — Warzone 2100"></div>', '<div class="mp-room-topline"><div class="mp-room-brand" role="img" aria-label="Strategy by Design — Warzone 2100"></div><div class="mp-room-map-heading"><span id="mp-room-map"></span><span id="mp-room-capacity"></span></div></div>')
s=s.replace('  <div class="mp-room-map-heading"><span id="mp-room-map"></span><span id="mp-room-capacity"></span></div>\n','')
s=s.replace('  <button id="mp-room-map-toggle"','  <div class="mp-room-icon-actions"><button id="mp-room-map-toggle"').replace('aria-controls="mp-room-map-preview">Map</button>','aria-controls="mp-room-map-preview" aria-label="Map" title="Map"><img src="/warzone/ui/icons/map-pin.svg" alt=""></button>')
s=s.replace('aria-controls="mp-room-options">Match options</button>','aria-controls="mp-room-options" aria-label="Match options" title="Match options"><img src="/warzone/ui/game-controls/gear.svg" alt=""></button></div>')
s=s.replace('  <label>Team<select','  <div class="mp-room-select-actions"><label><span class="sr-only">Team</span><select').replace('  <label>Slot<select','  <label><span class="sr-only">Slot</span><select').replace('aria-label="Your slot"></select></label>','aria-label="Your slot"></select></label></div>')
s=s.replace('>CLOSE</button>',' aria-label="Close">×</button>')
p.write_text(s)
edit(A/'multiplayer/room-ui.js',"node('option','',teamLabel(value))","node('option','','T'+teamLabel(value))")
edit(A/'multiplayer/room-ui.js',"node('option','',teamLabel(s.team))","node('option','','T'+teamLabel(s.team))")
edit(A/'multiplayer/room-ui.js',"node('option','',String(value+1))","node('option','','S'+String(value+1))")
p=R/'app/build.gradle.kts';s=p.read_text();s=s.replace('0.99.123','0.99.124').replace('95_000_223','95_000_224');p.write_text(s)
print('Scoped edits applied')
