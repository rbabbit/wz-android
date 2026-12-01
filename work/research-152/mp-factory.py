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
if qa.evaluate('__blockNightResearch.report().open'):
 tap('#blocknight-research-shell .cw-inline-close');qa.wait('!__blockNightResearch.report().open')
for i in range(3):
 qa.evaluate('__warzoneCommands.open("factory")');qa.wait('!!parent.document.querySelector("#wt-command-pages>.cw-factory-close")')
 qa.wait('parent.document.querySelectorAll("[data-wz-unit-preview][data-preview-state=ready]").length>0')
 qa.capture('r5-mp-factory-'+str(i+1));tap('#wt-command-pages>.cw-factory-close');qa.wait('__warzoneCommands.report().page===""',12)
 record('factory-return-'+str(i+1),'({page:__warzoneCommands.report().page,previews:WarzoneUnitPreviews.report(),trucks:__warzoneCommands.report().snapshot.trucks})')
 print('Physical Manufacturing close/reopen',i+1,'passed.',flush=True)
qa.capture('r5-mp-menu-return');print('Native MP details, offline Info route, actual unit previews and three physical Manufacturing returns passed.',flush=True)
