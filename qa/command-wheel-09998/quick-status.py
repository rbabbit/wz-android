import check98 as q
q.shot('quick-status');print(q.evaluate("(()=>{const g=document.getElementById('warzone-game-frame')?.contentWindow;return JSON.stringify({ui:window.WarzoneCommandWheel?.report(),quick:g?.QuickTowers?.report?.()});})()"))
