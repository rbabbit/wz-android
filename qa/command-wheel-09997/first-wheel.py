import check97 as q,json
print(q.evaluate("JSON.stringify({href:location.href, parent:window.parent.location.href, cw:typeof window.parent.WarzoneCommandWheel, same:window===window.parent})"));q.ui.tap('Open command wheel');q.ui.wait('Units');q.ui.tap('Units');q.shot('wheel-units-1');print(q.ui.labels()[-22:])
