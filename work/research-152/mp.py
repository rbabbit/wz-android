from pathlib import Path
import json,time,sys
import qa
Q=Path(__file__).resolve().parent;log=json.loads((Q/'multiplayer.json').read_text()) if (Q/'multiplayer.json').exists() else {}
def host(code):return qa.h['ev']('JSON.stringify('+code+')',True)
def wait_host(code,seconds=75):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  try:
   value=host(code)
   if value:return value
  except RuntimeError:pass
  time.sleep(.3)
 raise RuntimeError('MP state unavailable: '+code)
def tap(selector):
 view=qa.h['route']('mp-state')
 point=host('''(()=>{const frame=document.getElementById('warzone-game-frame'),d=frame?.contentDocument;const e=document.querySelector(SELECTOR)||d?.querySelector(SELECTOR);if(!e||e.disabled)throw Error('No control');const b=e.getBoundingClientRect();if(!b.width||!b.height)throw Error('Hidden control');const f=e.ownerDocument===d?frame.getBoundingClientRect():{x:0,y:0};return{x:f.x+b.x+b.width/2,y:f.y+b.y+b.height/2,dpr:devicePixelRatio}})()'''.replace('SELECTOR',json.dumps(selector)))
 qa.h['tap'](view['x']+point['x']*point['dpr']*view['scale'],view['y']+point['y']*point['dpr']*view['scale'])
def record(name,code):
 value=qa.evaluate(code);log[name]=value;(Q/'multiplayer.json').write_text(json.dumps(log,indent=2));return value
if '--resume' not in sys.argv:
 generation=qa.h['route']('mp-state')['landingGeneration']
 assert generation
 assert host("window.start(['--join=10.0.2.2:22252','--window','--resolution='+innerWidth+'x'+innerHeight,'--noshadows'])")
 host('(()=>{AndroidMultiplayer.landingSessionStarted('+json.dumps(generation)+');return true})()')
 wait_host('PcMultiplayerSession.phase==="room"',90);qa.capture('r5-mp-room');print('Private T1 room joined.',flush=True)
 wait_host('!!document.getElementById("mp-room-ready")&&!document.getElementById("mp-room-ready").disabled')
 tap('#mp-room-ready')
qa.wait('window.__warzoneCommands?.report()?.snapshot&&window.__blockNightResearch?.report()?.catalogCount>0',90)
record('world','({commands:__warzoneCommands.report().snapshot,research:__blockNightResearch.report()})');qa.capture('r5-mp-world');print('Private native MP world/research ready.',flush=True)
qa.evaluate('__blockNightResearch.open()');qa.wait('!!document.querySelector(".bn-native-cost")')
qa.wait('(()=>{try{return JSON.parse(LaunchedModule.FS.readFile("/tmp/wz-research-details.json",{encoding:"utf8"})).player===__warzoneCommands.report().snapshot.player}catch(_){return false}})()')
record('details','({research:__blockNightResearch.report(),native:JSON.parse(LaunchedModule.FS.readFile("/tmp/wz-research-details.json",{encoding:"utf8"})),previews:WarzoneUnitPreviews.report()})')
qa.capture('r5-mp-research')
topic=qa.evaluate('document.querySelector("[data-info-topic]").dataset.infoTopic')
tap('[data-info-topic='+json.dumps(topic)+']');qa.wait('!!document.querySelector(".bn-research-info article h2")')
record('info','({text:document.querySelector(".bn-research-info").textContent,selected:__blockNightResearch.report().selectedTopicIds})');qa.capture('r5-mp-info')
tap('.bn-research-info header button');qa.wait('!document.querySelector(".bn-research-info")');tap('#blocknight-research-shell .cw-inline-close');qa.wait('!__blockNightResearch.report().open')
for i in range(3):
 qa.evaluate('__warzoneCommands.open("factory")');qa.wait('!!parent.document.querySelector("#wt-command-pages>.cw-factory-close")')
 qa.wait('parent.document.querySelectorAll("[data-wz-unit-preview][data-preview-state=ready]").length>0')
 qa.capture('r5-mp-factory-'+str(i+1));tap('#wt-command-pages>.cw-factory-close');qa.wait('__warzoneCommands.report().page===""',12)
 record('factory-return-'+str(i+1),'({page:__warzoneCommands.report().page,previews:WarzoneUnitPreviews.report(),trucks:__warzoneCommands.report().snapshot.trucks})')
 print('Physical Manufacturing close/reopen',i+1,'passed.',flush=True)
qa.capture('r5-mp-menu-return');print('Native MP details, offline Info route, actual unit previews and three physical Manufacturing returns passed.',flush=True)
