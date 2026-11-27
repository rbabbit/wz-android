import check98 as q,json
r=q.evaluate("(()=>{const g=document.getElementById('warzone-game-frame').contentWindow;const t=g.__blockNightResearch.report();return JSON.stringify({selected:t.selectedTopicIds,assigns:t.directAssignments,failures:t.directFailures,adds:t.queueAdds,acks:t.commandAcks,rejects:t.commandRejects,queues:t.queues,sync:t.queueSyncs,errors:t.queueCommandErrors});})()");print(r)
