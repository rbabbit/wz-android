import check97 as q,json,time
code="""(()=>{const g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({tech:g.__blockNightResearch.report(),ended:g.__towersHtml.isEnded(),ui:window.WarzoneCommandWheel.report(),touch:g.__kalaWarzoneTouch.report().hudVisible,root:document.getElementById('cw-root').hidden});})()"""
r=q.evaluate(code);print(str(r)[:2400]);q.ui.tap('Open command wheel');print(str(q.evaluate(code))[:2400]);print(q.ui.labels()[-22:])
