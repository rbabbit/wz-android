import check99 as q,fastqa as f,cwqa as c,json
# Continue from the native Home screen, without restarting the observer's activity.
q.ui.tap('Maze Escort');q.ui.tap('CONTINUE');f.wait("!!document.querySelector('#escort-briefing[open]')",55);q.shot('final-maze-briefing');f.tap('#escort-briefing button')
f.wait("document.getElementById('warzone-game-frame').contentWindow.QuickTowers.report().snapshot?.phase==='escort-ready'",15)
q.shot('final-maze-ambush-marker')
reports=[]
for label,size,density in [('compact','1280x720','320'),('tablet','2048x1536','240')]:
 q.adb('shell','wm','size',size);q.adb('shell','wm','density',density)
 old=q.evaluate("document.getElementById('warzone-game-frame').contentWindow.QuickTowers.report().snapshot.gameTime")
 f.wait("document.getElementById('warzone-game-frame').contentWindow.QuickTowers.report().snapshot.gameTime>"+str(old+400),15)
 q.evaluate("(()=>{let e=document.getElementById('escort-radio');e.firstElementChild.textContent='Diagnostic radio layout';e.lastElementChild.textContent='Existing mission radio notification. Text wraps inside this screen below the live status row.';e.hidden=false;return true;})()")
 r=q.evaluate("(()=>{let e=document.getElementById('escort-radio'),h=document.getElementById('world-header'),s=getComputedStyle(e);return JSON.stringify({viewport:[innerWidth,innerHeight],radio:e.getBoundingClientRect().toJSON(),header:h.getBoundingClientRect().toJSON(),background:s.backgroundColor,color:s.color,layer:Number(s.zIndex),pickerLayer:Number(getComputedStyle(document.getElementById('quick-towers-picker')).zIndex),phase:document.getElementById('warzone-game-frame').contentWindow.QuickTowers.report().snapshot.phase});})()")
 assert r['radio']['top']>=r['header']['bottom'] and r['radio']['left']>=0 and r['radio']['right']<=r['viewport'][0] and r['background']=='rgb(17, 17, 17)' and r['color']=='rgb(244, 244, 244)' and r['layer']>r['pickerLayer'],r
 reports.append(r);q.shot('final-maze-radio-'+label);q.evaluate("document.getElementById('escort-radio').hidden=true;true")
c.tap('Menu');f.wait("!document.getElementById('cw-menu').hidden");c.tap('Return to main menu');q.ui.wait('Return to Maze Escort?');q.shot('final-maze-return');q.ui.tap('Cancel');f.wait("!!document.getElementById('warzone-game-frame').contentWindow.QuickTowers.report().snapshot.phase");(q.O/'maze-layouts.json').write_text(json.dumps(reports,indent=2));print('Maze native launch, marker, layouts and cancel return passed',flush=True)
