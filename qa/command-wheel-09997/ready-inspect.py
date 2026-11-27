import check97 as q,json
q.shot('original-ready-inspection');print(q.ui.labels()[-20:]);print(q.evaluate("JSON.stringify({cw:!!window.WarzoneCommandWheel,skin:document.documentElement.dataset.commandUi||'',url:location.href,ready:document.getElementById('warzone-game-frame')?.contentWindow.__kalaWarzoneTouch?.report?.().hudVisible})"))
