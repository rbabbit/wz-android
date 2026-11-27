import check97 as q,json,time
q.ui.wait('Wave 1',35);q.shot('delivery-quick-ready');print(q.ui.labels()[-22:],flush=True)
q.ui.tap('Open command wheel');q.ui.wait('T1');q.shot('delivery-quick-wheel-ready');q.ui.tap('Build');q.shot('delivery-quick-build');print(q.evaluate('JSON.stringify(window.WarzoneCommandWheel.report())'),flush=True)
q.ui.back();q.ui.back();q.ui.wait('Return');print(q.ui.labels()[-12:],flush=True)
