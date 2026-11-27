import check98 as q
print(q.evaluate("(()=>{const g=document.getElementById('warzone-game-frame')?.contentWindow;return JSON.stringify({active:g?.__towersHtml?.isActive?.(),clock:g?.__warzoneCommands?.report?.().snapshot?.gameTime,ui:window.WarzoneCommandWheel?.report()});})()"))
