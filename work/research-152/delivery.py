from pathlib import Path
import json,time
import qa
Q=Path(__file__).resolve().parent
log={}
def record(name,code):
 value=qa.evaluate(code);log[name]=value;(Q/'delivery-journey.json').write_text(json.dumps(log,indent=2));return value
qa.wait('window.__blockNightResearch?.report().catalogCount>0',75)
qa.evaluate('__blockNightResearch.open()');qa.wait('!!document.querySelector(".bn-native-cost")')
qa.wait('Array.from(document.querySelectorAll(".bn-lab-preview")).length===5&&Array.from(document.querySelectorAll(".bn-lab-preview")).every(e=>e.dataset.previewState==="ready")')
record('initial','({research:__blockNightResearch.report(),details:JSON.parse(LaunchedModule.FS.readFile("/tmp/wz-research-details.json",{encoding:"utf8"})),previews:WarzoneUnitPreviews.report(),viewport:{w:parent.innerWidth,h:parent.innerHeight}})')
qa.capture('r4-research-wide')
qa.tap('[data-info-topic="R-Cyborg-Metals01"]');qa.wait('!!document.querySelector(".bn-research-info article h2")')
info=record('info','({text:document.querySelector(".bn-research-info").textContent,selected:__blockNightResearch.report().selectedTopicIds})')
assert 'kinetic armour +35%' in info['text']and'Factory Module'in info['text']and info['selected']==[]
qa.capture('r4-info-wide');qa.adb('shell','input','keyevent','4')
qa.wait('!document.querySelector(".bn-research-info")&&__blockNightResearch.report().open')
qa.tap('[data-topic-id="R-Defense-MortarPit"]');qa.tap('[data-topic-id="R-Cyborg-Metals01"]')
style=record('selected','({ids:__blockNightResearch.report().selectedTopicIds,bg:getComputedStyle(document.querySelector(".bn-tech-assign")).backgroundColor,color:getComputedStyle(document.querySelector(".bn-tech-assign")).color})')
assert style['ids']==['R-Defense-MortarPit','R-Cyborg-Metals01'];assert style['bg']=='rgb(255, 159, 0)',style
qa.capture('r4-selected-wide');qa.tap('.bn-tech-assign')
qa.wait('__blockNightResearch.report().labs.some(l=>l.topicId==="R-Defense-MortarPit")&&!__blockNightResearch.report().runner')
record('native-started','({research:__blockNightResearch.report(),queues:__warzoneCommands.report().snapshot.researchQueues})');qa.capture('r4-research-started')
qa.tap('.bn-tech-queue-remove')
qa.wait('__blockNightResearch.report().queueRemovals>0&&__warzoneCommands.report().snapshot.researchQueues.every(q=>!q.topicIds.includes("R-Cyborg-Metals01"))',15)
record('native-removed','({research:__blockNightResearch.report(),queues:__warzoneCommands.report().snapshot.researchQueues})')
print('r4 native details/previews, independent Info, amber Start, ordered native research/queue and removal passed.',flush=True)
qa.wait('(()=>{const d=JSON.parse(LaunchedModule.FS.readFile("/tmp/wz-research-details.json",{encoding:"utf8"})).topics["R-Defense-MortarPit"];return d.currentPoints===d.points&&__blockNightResearch.report().labs[0].idle})()',60)
record('native-completed','({research:__blockNightResearch.report(),topic:JSON.parse(LaunchedModule.FS.readFile("/tmp/wz-research-details.json",{encoding:"utf8"})).topics["R-Defense-MortarPit"]})');qa.capture('r4-research-completed')
print('r4 native Mortar Pit research completed.',flush=True)
