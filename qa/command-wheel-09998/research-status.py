import check98 as q,json,time
print(q.evaluate("(()=>{const g=document.getElementById('warzone-game-frame').contentWindow;const t=g.__blockNightResearch.report();return JSON.stringify({completed:t.completedEvents,last:t.lastCompleted,labs:t.labs,queues:t.queues,error:t.bridgeErrors,pending:t.pendingClose});})()"))
