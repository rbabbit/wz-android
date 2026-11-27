from pathlib import Path
p=Path('app/src/main/assets/warzone/ui/command-wheel.js');s=p.read_text();s=s.replace("style(g.document,true);chrome();", """style(g.document,true);chrome();
    for(const doc of docs())for(const id of ['blocknight-combat-hud','lab-ops','wt-field-centre','wt-field-toggle']){const e=doc.getElementById(id);if(e)e.style.setProperty('display','none','important');}
    const report=g.__warzoneCommands?.report?.();
    const anyPanel=Boolean(report?.page||report?.buildOpen||g.__blockNightResearch?.report?.().open||find('#warzone-towers-help-overlay:not([hidden])')||g.__warzoneIntelligence?.isOpen?.());
    const helpFrame=find('#warzone-towers-help iframe');
    if(helpFrame?.contentDocument?.body){style(helpFrame.contentDocument);helpFrame.contentDocument.documentElement.classList.add('cw-guide');}
    for(const row of D.querySelectorAll('.wt-factory-design-row')){
      const label=row.querySelector('.wt-factory-design-copy strong')?.textContent||'';
      const file={'Heavy Gunner Cyborg':'Cyborg Heavy-Gunner.gif','Machinegunner Cyborg':'Machinegun.gif','Flamer Cyborg':'Flamer.gif'}[label];
      const art=row.querySelector('.wt-recipe-art');if(file&&art&&!art.dataset.cwArt){art.innerHTML='<img alt="" src="/warzone/research-icons/'+encodeURIComponent(file)+'">';art.dataset.cwArt='true';}
    }""")
s=s.replace("root.querySelector('#cw-flags').hidden=state.mode==='maze'||state.mode==='quick';", """root.querySelector('#cw-flags').hidden=state.mode==='maze'||state.mode==='quick'||anyPanel;
    for(const key of ['combat','repair']){const b=root.querySelector('#cw-flags [data-cw="'+key+'"]');const on=target(key)?.getAttribute('aria-pressed')==='true';if(b)b.textContent=(key==='combat'?'All Combat':'Repair')+' '+(on?'ON':'OFF');}""")
s=s.replace("b.querySelector('strong').textContent=title;", "b.querySelector('strong').textContent=title;b.querySelector('.cw-panelclose').setAttribute('aria-label','Close '+title);")
p.write_text(s)
# Verify all proposed native thumbnails exist. Otherwise use the native existing fallback.
for n in ['Cyborg Heavy-Gunner.gif','Machinegun.gif','Flamer.gif']:
 if not (Path('app/src/main/assets/warzone/research-icons')/n).exists():
  s=p.read_text();import re;s=re.sub(r"'[^']+':'"+re.escape(n)+r"',?",'',s);p.write_text(s)
p=Path('app/src/main/assets/warzone/ui/command-wheel.css');s=p.read_text()+'''
html[data-command-ui=wheel] #wt-sidebar-catalogue{background:transparent!important}
html[data-command-ui=wheel] #wt-sidebar-catalogue button{background:transparent!important;border-bottom:1px solid #555!important;border-radius:0!important}
html[data-command-ui=wheel] #wt-sidebar-catalogue button strong{font-size:16px!important}
html[data-command-ui=wheel] #wt-command-pages .wt-factory-design-row{background:transparent!important;border-bottom:1px solid #555!important;border-radius:0!important;margin-bottom:0!important}
html[data-command-ui=wheel] #wt-command-pages .wt-factory-design-select[aria-pressed=true]{background:transparent!important;outline:0!important;color:#fff!important}
html[data-command-ui=wheel] #wt-command-pages .wt-factory-produce{background:#ededeb!important;color:#101214!important;border:1px solid #777!important}
html[data-command-ui=wheel] #wt-command-pages .wt-factory-design-copy strong{font-size:16px!important}
html.cw-guide[data-command-ui=wheel],html.cw-guide[data-command-ui=wheel] body{background:#111315!important;color:#f5f5ef!important;font-family:CommandWheel,sans-serif!important;--bg:#111315;--panel:#171a1d;--control:#24272a;--text:#f5f5ef;--muted:#c6c5c1}
html.cw-guide[data-command-ui=wheel] .tools,html.cw-guide[data-command-ui=wheel] .workspace,html.cw-guide[data-command-ui=wheel] .workspace>nav,html.cw-guide[data-command-ui=wheel] .workspace>main{background:#111315!important;color:#f5f5ef!important;border-color:#666!important}
html.cw-guide[data-command-ui=wheel] button,html.cw-guide[data-command-ui=wheel] .card,html.cw-guide[data-command-ui=wheel] input{background:#1b1e20!important;color:#f5f5ef!important;border-color:#777!important;background-image:none!important}
html.cw-guide[data-command-ui=wheel] button.selected,html.cw-guide[data-command-ui=wheel] button[aria-pressed=true]{background:#432b0e!important;color:#ffad28!important}
''';p.write_text(s)
