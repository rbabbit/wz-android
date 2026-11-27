from pathlib import Path
r=Path.cwd();q=r/'work/campaign-wheel-111'
p=r/'app/build.gradle.kts';s=p.read_text().replace('95_000_210','95_000_211').replace('0.99.110','0.99.111');p.write_text(s)
p=r/'app/src/main/assets/warzone/ui/command-wheel.js';s=p.read_text()
s=s.replace("  function show(){", "  const inPlaceMenu=()=>state.mode==='quick'||state.mode==='campaign';\n  function show(){")
s=s.replace("!(state.open||state.mode==='quick'&&state.menu)","!(state.open||inPlaceMenu()&&state.menu)")
s=s.replace("!state.menu||state.mode==='quick'", "!state.menu||inPlaceMenu()")
s=s.replace("state.mode==='quick'&&state.menu?'Back to command wheel'", "inPlaceMenu()&&state.menu?'Back to command wheel'")
s=s.replace("if(key==='close'&&state.mode==='quick'&&state.menu)","if(key==='close'&&inPlaceMenu()&&state.menu)")
s=s.replace("if(state.mode==='quick'&&state.menu){state.menu=false", "if(inPlaceMenu()&&state.menu){state.menu=false")
s=s.replace("state.mode=g.QuickTowers?.escort?'maze':quick?'quick':find('#game-controls')?'multiplayer':'standard';", "state.mode=g.__warzoneCampaign?'campaign':g.QuickTowers?.escort?'maze':quick?'quick':find('#game-controls')?'multiplayer':'standard';")
s=s.replace("const wheelLayout=state.mode+(state.mode==='quick'&&state.menu?'-menu':'');", "const wheelLayout=state.mode+(inPlaceMenu()&&state.menu?'-menu':'');")
old="const keys=state.mode==='quick'&&state.menu?['save','music','speed']:state.mode==='maze'?['build','follow','speed','intelligence','start','menu']:state.mode==='quick'?['menu','t1','t2','t3','t4','map']:['build','factory','patrol','units','combat','research'];"
new="const keys=state.mode==='campaign'?(state.menu?['save','queue','players','music','help']:['menu','build','factory','patrol','units','combat','research']):state.mode==='quick'&&state.menu?['save','music','speed']:state.mode==='maze'?['build','follow','speed','intelligence','start','menu']:state.mode==='quick'?['menu','t1','t2','t3','t4','map']:['build','factory','patrol','units','combat','research'];"
assert old in s;s=s.replace(old,new)
s=s.replace("root.querySelector('#cw-sectors').innerHTML=keys.map(sector).join('');lastMode=wheelLayout;", """root.querySelector('#cw-sectors').innerHTML=keys.map(sector).join('');
      const wheel=root.querySelector('#cw-wheel');wheel.classList.toggle('cw-campaign',state.mode==='campaign');
      if(state.mode==='campaign'){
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
      lastMode=wheelLayout;show();""")
s=s.replace("await close();state.menu=true;show();", "await close();state.menu=true;lastMode='';update();show();")
p.write_text(s)
p=r/'app/src/main/assets/warzone/ui/command-wheel.css';s=p.read_text();s+='''
/* Campaign: approved main/menu discs swap in exactly the same footprint. */
html[data-command-ui=wheel][data-cw-mode=campaign] #cw-header>div{display:none!important}
html[data-command-ui=wheel][data-cw-mode=campaign] #cw-match{position:absolute;left:55%;transform:translateX(-50%);margin-left:0;max-width:40vw}
html[data-command-ui=wheel][data-cw-mode=campaign] #cw-wheel.cw-campaign{box-sizing:border-box;border:1px solid #aaa;background:repeating-conic-gradient(from var(--cw-start),#888 0deg .3deg,transparent .3deg var(--cw-step)),radial-gradient(circle,#252729,#111315)}
html[data-command-ui=wheel][data-cw-mode=campaign] #cw-wheel :is(#cw-disc,#cw-active){display:none!important}
html[data-command-ui=wheel][data-cw-mode=campaign] #cw-wheel #cw-sectors button{font-size:clamp(11px,1.15vw,14px)}
html[data-command-ui=wheel][data-cw-mode=campaign] #cw-wheel .cw-sector-label{width:31%;gap:3px;line-height:1.2}
html[data-command-ui=wheel][data-cw-mode=campaign] #cw-wheel #cw-sectors button.cw-selected{background:#47300e99!important}
html[data-command-ui=wheel][data-cw-mode=campaign] #cw-wheel [data-cw=menu] .cw-sector-label{color:#ffad28}
html[data-command-ui=wheel][data-cw-mode=campaign] #cw-wheel [data-cw=menu] .cw-sector-label>img{filter:invert(73%) sepia(84%) saturate(1119%) hue-rotate(339deg) brightness(103%)}
''';p.write_text(s)
p=r/'app/src/main/assets/warzone/index-campaign.html';s=p.read_text();needle="            const graphicsConfig = 'terrainMode=1\\nterrainShadingQuality=512\\ntextureSize=2048\\n';";assert needle in s
s=s.replace(needle,"""            let graphicsConfig = 'terrainMode=1\\nterrainShadingQuality=512\\ntextureSize=2048\\n';
            // SwiftShader advertises compressed arrays but renders this terrain black.
            // Apply the narrow fallback here because startup recreates native config.
            let graphicsProbe;
            try {
              graphicsProbe = document.createElement('canvas').getContext('webgl2');
              const info = graphicsProbe?.getExtension('WEBGL_debug_renderer_info');
              const renderer = info ? String(graphicsProbe.getParameter(info.UNMASKED_RENDERER_WEBGL)) : '';
              const softwareFallback = /swiftshader/i.test(renderer);
              if (softwareFallback) graphicsConfig += 'textureCompression=0\\n';
              Module.blockNightGraphicsCompatibility = {renderer, uncompressedTerrain:softwareFallback};
            } catch (_) { /* Retain the native compression choice if detection is unavailable. */ }
            finally { graphicsProbe?.getExtension('WEBGL_lose_context')?.loseContext(); }""");p.write_text(s)
s=(r/'work/quick-speed-110/build110.py').read_text().replace('0.99.109-Quick-Services','0.99.110-Quick-Speed');(q/'build111.py').write_text(s)
print('Campaign wheel and narrow software-renderer fallback implemented.')
