import check98 as q,cwqa as c,json,time
q.ui.tap('Mortar Pit');q.ui.wait('ADD TO LAB');q.ui.tap('ADD TO LAB 1 QUEUE');q.ui.tap('Close RESEARCH');q.shot('research-running-1');end=time.monotonic()+90
while time.monotonic()<end:
 r=q.evaluate("(()=>{const g=document.getElementById('warzone-game-frame').contentWindow;const t=g.__blockNightResearch.report();return JSON.stringify({completed:t.completedEvents,last:t.lastCompleted,labs:t.labs,errors:t.bridgeErrors});})()")
 if r.get('completed',0):break
 time.sleep(.5)
(q.O/'research-completed-1.json').write_text(json.dumps(r,indent=2));print(r,flush=True);q.shot('research-completed-1');c.tap('Open command wheel');c.tap('Units');c.tap('Intelligence');q.ui.wait('Mortar Pit');q.shot('intelligence-report-1');r=q.evaluate("(()=>{const g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({intel:g.__warzoneIntelligence.report(),bounds:document.getElementById('wt-intelligence-panel').getBoundingClientRect().toJSON(),previewClass:document.getElementById('wt-intelligence-preview').className});})()");(q.O/'intelligence-report-1.json').write_text(json.dumps(r,indent=2));print({'selected':r['intel']['selectedId'],'preview':r['intel']['preview'],'error':r['intel']['lastError']},flush=True)
