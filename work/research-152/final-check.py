from pathlib import Path
import json,time
import qa
Q=Path(__file__).resolve().parent;log={}
def record(k,code):
 v=qa.evaluate(code);log[k]=v;(Q/'final-candidate.json').write_text(json.dumps(log,indent=2));return v
qa.wait('window.__blockNightResearch?.report().catalogCount>0',75)
qa.evaluate('__blockNightResearch.open()');qa.wait('!!document.querySelector(".bn-native-cost")')
qa.wait('document.querySelector(".bn-native-cost").textContent.includes("0:")')
record('native','({research:__blockNightResearch.report(),details:JSON.parse(LaunchedModule.FS.readFile("/tmp/wz-research-details.json",{encoding:"utf8"})),rows:document.querySelectorAll(".bn-tech-row").length})')
qa.tap('[data-topic-id="R-Cyborg-Metals01"]');qa.wait('__blockNightResearch.report().selectedTopicIds.includes("R-Cyborg-Metals01")',10)
v=record('selected','({ids:__blockNightResearch.report().selectedTopicIds,bg:getComputedStyle(document.querySelector(".bn-tech-assign")).backgroundColor})');assert v['ids']==['R-Cyborg-Metals01']and v['bg']=='rgb(255, 159, 0)'
qa.wait('Array.from(document.querySelectorAll(".bn-lab-preview")).every(e=>e.dataset.previewState==="ready")');qa.capture('r7-research')
qa.tap('[data-info-topic="R-Cyborg-Metals01"]');qa.wait('!!document.querySelector(".bn-research-info article h2")');v=record('info','({text:document.querySelector(".bn-research-info").textContent,selected:__blockNightResearch.report().selectedTopicIds})');assert 'kinetic armour +35%'in v['text']and v['selected']==['R-Cyborg-Metals01'];qa.capture('r7-info')
qa.adb('shell','input','keyevent','4');qa.wait('!document.querySelector(".bn-research-info")&&__blockNightResearch.report().open')
qa.tap('#blocknight-research-shell .cw-inline-close');qa.wait('!__blockNightResearch.report().open')
for i in range(2):
 qa.evaluate('__warzoneCommands.open("factory")');qa.wait('!!parent.document.querySelector("#wt-command-pages>.cw-factory-close")');qa.tap('#wt-command-pages>.cw-factory-close',True);qa.wait('__warzoneCommands.report().page===""',12);print('r7 physical Manufacturing return',i+1,flush=True)
record('returned','({page:__warzoneCommands.report().page,research:__blockNightResearch.report().open,canvasRestored:__blockNightResearch.report().canvasRestored})');qa.capture('r7-battlefield-return');print('r7 focused UI/native data/Info/physical close checks passed.',flush=True)
