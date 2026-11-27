import check97 as q,json
r=q.evaluate("JSON.stringify({dock:[...document.querySelectorAll('#lab-ops')].map(e=>({inline:e.getAttribute('style'),display:getComputedStyle(e).display,cls:e.className})),research:[...document.querySelectorAll('#blocknight-research-shell')].map(e=>({hidden:e.hidden,cls:e.className,doc:e.ownerDocument.location.href})),ui:window.WarzoneCommandWheel.report()})");print(r)
q.ui.tap('Close RESEARCH');q.ui.tap('Open command wheel');q.ui.tap('Manufacture');q.ui.wait('Close MANUFACTURING');q.shot('manufacturing-1');print(q.ui.labels()[-18:])
