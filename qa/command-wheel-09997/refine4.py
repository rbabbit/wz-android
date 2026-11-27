from pathlib import Path
p=Path('app/src/main/assets/warzone/ui/command-wheel.js');s=p.read_text().replace("const p=find('#quick-towers-picker');if(p){p.hidden=!p.hidden;return true;}return false;", "const tier=find('#quick-towers-wheel button[aria-pressed=\"true\"]')||find('#quick-towers-wheel button');if(tier){tier.click();return true;}return false;")
s=s.replace("if(helpFrame?.contentDocument?.body){style(helpFrame.contentDocument);helpFrame.contentDocument.documentElement.classList.add('cw-guide');}","""if(helpFrame?.src){
      const url=new URL(helpFrame.src,location.href);
      if(url.searchParams.get('inGameUi')!=='command-wheel'){url.searchParams.set('inGameUi','command-wheel');helpFrame.src=url.href;}
    }""")
p.write_text(s)
p=Path('app/src/main/assets/guide/guide.js');s=p.read_text();assert "if(new URLSearchParams(location.search).get('inGameUi')" not in s;s=s.replace("  'use strict';", """  'use strict';
  if(new URLSearchParams(location.search).get('inGameUi')==='command-wheel'){
    document.documentElement.dataset.commandUi='wheel';document.documentElement.classList.add('cw-guide');
    const theme=document.createElement('link');theme.rel='stylesheet';theme.href='../warzone/ui/command-wheel.css';document.head.appendChild(theme);
  }""",1);p.write_text(s)
p=Path('app/src/main/assets/warzone/ui/command-wheel.css');s=p.read_text()+'''
html.cw-guide[data-command-ui=wheel] :is(h1,h2,h3,h4,strong,b,p,li,dt,dd,small,a,.muted,.note,.topic-row,.facts span,.branch-note,.notice){color:#f5f5ef!important;font-family:CommandWheel,sans-serif!important}
html.cw-guide[data-command-ui=wheel] button{border-image:none!important;border:1px solid #666!important;padding:7px 10px!important;border-radius:6px!important}
html.cw-guide[data-command-ui=wheel] .workspace>main,html.cw-guide[data-command-ui=wheel] #main{background:#111315!important;color:#f5f5ef!important}
html.cw-guide[data-command-ui=wheel] .card{border-image:none!important;border:0!important;border-bottom:1px solid #555!important;border-radius:0!important;background:transparent!important}
''';p.write_text(s)
p=Path('app/src/main/java/com/rbabbit/blocknight/warzone/MainActivity.java');s=p.read_text();s=s.replace('height / ((MIN_ENGINE_CSS_HEIGHT + COMMAND_STRIP_CSS_HEIGHT) * density)', 'height / ((MIN_ENGINE_CSS_HEIGHT + (InGameUiSettings.commandWheel(this) && (isQuickTowersBattle() || isMazeEscortBattle()) ? 96f : COMMAND_STRIP_CSS_HEIGHT)) * density)');p.write_text(s)
p=Path('qa/command-wheel-09997/check97.py');s=p.read_text().replace(' end=time.monotonic()+seconds\n while time.monotonic()<end:\n  labels=ui.labels()',' end=time.monotonic()+seconds;stable=0\n while time.monotonic()<end:\n  labels=[(a,b,c) for a,b,c in ui.labels() if c!="[0,0][0,0]"]').replace("and not any('DEPLOYING TO THE BATTLEFIELD' in a or a=='Loading ...' for a,b,c in labels):return", "and not any(any(word in a.lower() for word in ['deploying','preparing the match','loading']) for a,b,c in labels):\n   stable+=1\n   if stable>=3:return\n  else:stable=0");p.write_text(s)
