import qa,json
from ffa_check import check,save
r=qa.evaluate('QuickTowers.report()');check('maze native rejection retains armed selection and quota',r['placementArmed'] and r['snapshot']['escort']['builds'].get('PillBox1',0)==0,r['snapshot']['message'])
qa.adb('shell','input','keyevent','4');qa.wait('!QuickTowers.report().placementArmed');check('maze Android Back cancels placement without a late picker return',qa.evaluate('parent.document.querySelector("#quick-towers-picker").hidden'))
qa.tap('#cw-shortcuts [data-cw=wheel]',True);qa.wait('parent.document.documentElement.dataset.cwOpen==="true"');qa.tap('#cw-sectors [data-cw=build]',True);qa.wait('!parent.document.querySelector("#quick-towers-picker").hidden');check('maze physical wheel returns to Build after cancellation',True)
initial=json.loads((qa.Q/'maze-first-pass-placed.json').read_text())['snapshot'];now=qa.evaluate('QuickTowers.report().snapshot');baseline={v['id']:v['tile']for v in initial['escort']['convoy']}
check('maze real convoy movement resumes after Build and Back',initial['session']==now['session'] and any(v['tile']!=baseline.get(v['id'])for v in now['escort']['convoy']),{'before':initial['escort']['convoy'],'after':now['escort']['convoy']});save('maze-convoy-moved',now);qa.capture('maze-convoy-moved')
