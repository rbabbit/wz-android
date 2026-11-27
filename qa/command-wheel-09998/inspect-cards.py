import check98 as q
print(q.evaluate("(()=>{const g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({cards:[...g.document.querySelectorAll('.bn-tech-card')].slice(0,2).map(e=>e.outerHTML.slice(0,350)),shellParent:g.document.getElementById('blocknight-research-shell')?.parentElement.id});})()"))
