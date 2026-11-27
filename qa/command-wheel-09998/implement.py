from pathlib import Path
p=Path('app/src/main/assets/warzone/ui/command-wheel.js');s=p.read_text();s=s.replace('<strong>WARZONE 2100</strong>','<strong id="cw-brand" aria-label="Strategy by Design - Warzone 2100"><img src="'+"'+A+'"+'command-wheel-brand.png" alt="Strategy by Design - Warzone 2100"></strong>')
s=s.replace("D.body.appendChild(root);state.mounted=true;", "root.insertAdjacentHTML('beforeend','<div id=\"cw-radar-frame\" hidden aria-hidden=\"true\"><img src=\"'+A+'command-wheel-north.png\" alt=\"\"></div>');\n    D.body.appendChild(root);state.mounted=true;")
s=s.replace("function update(){", """function radarChrome(g){
    const frame=D.getElementById('warzone-game-frame'),box=root.querySelector('#cw-radar-frame');
    const bounds=g.__kalaWarzoneTouch?.nativeSelectionBounds?.(),radar=bounds?.radar;
    const visible=state.mode!=='quick'&&state.mode!=='maze'&&radar&&frame;
    box.hidden=!visible;if(!visible){state.radar=null;return;}
    const f=frame.getBoundingClientRect(),sx=f.width/g.innerWidth,sy=f.height/g.innerHeight;
    const rect={left:f.left+radar.left*sx,top:f.top+radar.top*sy,width:(radar.right-radar.left)*sx,height:(radar.bottom-radar.top)*sy};
    if(!Object.values(rect).every(Number.isFinite)||rect.width<16||rect.height<16){box.hidden=true;state.radar=null;return;}
    box.style.left=(rect.left-9)+'px';box.style.top=(rect.top-9)+'px';box.style.width=(rect.width+18)+'px';box.style.height=(rect.height+18)+'px';
    state.radar=rect;
  }
  function update(){""")
s=s.replace("style(g.document,true);chrome();","style(g.document,true);chrome();radarChrome(g);")
p.write_text(s)
p=Path('app/src/main/assets/warzone/ui/command-wheel.css');s=p.read_text()+'''
/* Approved compact cover lettering; original UI remains outside this scope. */
html[data-command-ui=wheel] #cw-header #cw-brand{position:relative;display:block;flex:none;width:clamp(160px,22vw,270px);height:22px;padding:0;border:0;overflow:hidden}
html[data-command-ui=wheel] #cw-header #cw-brand img{position:absolute;width:100%;height:auto;max-width:none;left:0;top:50%;transform:translateY(-47.2%);filter:none}
html[data-command-ui=wheel] #cw-units>header>strong,html[data-command-ui=wheel] .cw-panelbar>strong{border-left:0!important;padding-left:0!important}
/* Reset the old centred panel geometry and keep the native model aperture clear. */
html[data-command-ui=wheel] #wt-intelligence-panel{transform:none!important;background:transparent!important;max-width:calc(100vw - 28px)!important;overflow:hidden!important}
html[data-command-ui=wheel] #wt-intelligence-panel::before{background:#111315!important;border-radius:9px}
html[data-command-ui=wheel] #wt-intelligence-panel .wt-intel-history,html[data-command-ui=wheel] #wt-intelligence-panel .wt-intel-detail{min-width:0;min-height:0}
html[data-command-ui=wheel] #wt-intelligence-panel .wt-intel-content{min-height:0;flex:1}
html[data-command-ui=wheel] #wt-intelligence-search{border:1px solid #555;background:#1b1e20;color:#f5f5ef}
html[data-command-ui=wheel] #wt-intelligence-list>button.active{background:#423018;color:#fff}
html[data-command-ui=wheel] #cw-radar-frame{position:absolute;box-sizing:border-box;border:14px solid transparent;border-image:url('/warzone/ui/command-wheel-radar-frame.png') 125 stretch;pointer-events:none;z-index:-1}
html[data-command-ui=wheel] #cw-radar-frame>img{position:absolute;left:50%;top:-29px;width:36px;height:36px;transform:translateX(-50%);filter:none;max-width:none}
html[data-command-ui=wheel] #wt-game-notice{left:50%!important;right:auto!important;top:calc(var(--cw-header) + 12px)!important;transform:translateX(-50%);width:max-content;max-width:min(420px,calc(100vw - 32px))!important;background:#101214!important;border:1px solid #999!important;border-radius:8px!important;padding:10px 15px!important;color:#fff!important;font:15px/1.3 CommandWheel,sans-serif!important}
html[data-command-ui=wheel] #wt-game-notice strong{font-weight:600!important;color:#fff!important}
html[data-command-ui=wheel] #wt-game-notice span{color:#eee!important;font:13px/1.35 CommandWheel,sans-serif!important}
''';p.write_text(s)
p=Path('app/build.gradle.kts');s=p.read_text().replace('95000197','95000198').replace('0.99.97','0.99.98');p.write_text(s)
