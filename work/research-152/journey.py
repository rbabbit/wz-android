from pathlib import Path
import json,time
import qa
Q=Path(__file__).resolve().parent
log={}
def record(name,code):
 value=qa.evaluate(code);log[name]=value;(Q/'journey.json').write_text(json.dumps(log,indent=2));return value
qa.wait('window.__blockNightResearch?.report().catalogCount>0',60)
qa.evaluate('__blockNightResearch.open()')
qa.wait('!!document.querySelector(".bn-native-cost")')
qa.wait('Array.from(document.querySelectorAll(".bn-lab-preview")).length===5&&Array.from(document.querySelectorAll(".bn-lab-preview")).every(e=>e.dataset.previewState==="ready")')
record('native-details','({research:__blockNightResearch.report(),native:JSON.parse(LaunchedModule.FS.readFile("/tmp/wz-research-details.json",{encoding:"utf8"})),previews:WarzoneUnitPreviews.report(),rows:Array.from(document.querySelectorAll(".bn-tech-row")).map(e=>({text:e.textContent,info:e.querySelector(".bn-tech-info").getBoundingClientRect().toJSON(),row:e.getBoundingClientRect().toJSON()}))})')
qa.capture('delivery-research-wide')
qa.tap('[data-info-topic="R-Cyborg-Metals01"]')
qa.wait('!!document.querySelector(".bn-research-info article h2")')
value=record('info','({text:document.querySelector(".bn-research-info").textContent,selected:__blockNightResearch.report().selectedTopicIds})')
assert 'kinetic armour +35%' in value['text'] and 'Factory Module' in value['text'] and value['selected']==[]
qa.capture('delivery-info-wide')
qa.adb('shell','input','keyevent','4')
qa.wait('!document.querySelector(".bn-research-info")&&__blockNightResearch.report().open')
qa.tap('[data-topic-id="R-Cyborg-Metals01"]')
qa.tap('[data-topic-id="R-Defense-MortarPit"]')
selection=record('selection','__blockNightResearch.report().selectedTopicIds')
assert selection==['R-Cyborg-Metals01','R-Defense-MortarPit'],selection
qa.capture('delivery-selected-wide')
qa.tap('.bn-tech-assign')
qa.wait('__blockNightResearch.report().labs.some(l=>l.topicId==="R-Cyborg-Metals01")')
record('research-started','({research:__blockNightResearch.report(),native:__warzoneCommands.report().snapshot.researchQueues})')
qa.capture('delivery-research-started')
qa.tap('.bn-tech-queue-remove')
qa.wait('__blockNightResearch.report().queueRemovals>0&&__warzoneCommands.report().snapshot.researchQueues.every(q=>!q.topicIds.includes("R-Defense-MortarPit"))')
record('queue-removed','({research:__blockNightResearch.report(),native:__warzoneCommands.report().snapshot.researchQueues})')
# Native research is left running during normal menu/keyboard returns.
qa.tap('.cw-inline-close');qa.wait('!__blockNightResearch.report().open')
qa.evaluate('__warzoneCommands.open("design")')
qa.wait('!!parent.document.querySelector("#wt-design-name-button")')
qa.tap('#wt-design-name-button',True)
record('rename-open','({inputs:Array.from(parent.document.querySelectorAll("input:not([type=hidden])")).map(e=>({id:e.id,type:e.type})),page:__warzoneCommands.report().page})')
qa.adb('shell','input','keyevent','4')
time.sleep(.3)
qa.adb('shell','input','keyevent','4')
qa.evaluate('(()=>{__warzoneCommands.close();return __blockNightResearch.open();})()')
qa.wait('__blockNightResearch.report().open')
record('keyboard-return','({research:__blockNightResearch.report().open,error:window.__blockNightLastWindowError})')
qa.wait('__blockNightResearch.report().completedEvents>0',65)
record('native-completion','({research:__blockNightResearch.report(),native:JSON.parse(LaunchedModule.FS.readFile("/tmp/wz-research-details.json",{encoding:"utf8"})).topics["R-Cyborg-Metals01"]})')
qa.capture('delivery-research-completed')
print('Exact delivery: native details/previews, Info, Back, ordered selection/Start, queue removal, keyboard return and native completion observed.',flush=True)
