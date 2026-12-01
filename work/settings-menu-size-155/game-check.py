import qa,json,time,sys,struct
mode=sys.argv[1];level=int(sys.argv[2]);tier=mode in ['quick','maze'];Q=qa.Q;resume='--resume-selection'in sys.argv
opened='!parent.document.querySelector("#quick-towers-picker").hidden'if mode=='maze'else'QuickTowers.report().buildMenuOpen'if tier else'__warzoneCommands.report().buildOpen'
def save(name,value):Q.joinpath(name+'.json').write_text(json.dumps(value,indent=2));return value
def check(name,passed,details=None):
    path=Q/'GAME-CHECKS.json';rows=json.loads(path.read_text())if path.exists()else[]
    rows.append({'mode':mode,'level':level,'check':name,'passed':bool(passed),'details':details,'apkSHA256':json.loads((Q/'INSTALLED.json').read_text())['sha256']});path.write_text(json.dumps(rows,indent=2))
    print(('PASS 'if passed else 'FAIL ')+mode+' '+name,flush=True)
    if not passed:raise AssertionError(name+': '+str(details))

qa.wait('!!window.QuickTowers?.report()?.snapshot' if tier else '!!window.__warzoneCommands?.report()?.snapshot',120)
qa.wait('window.__kalaWarzoneTouch?.report()?.hudVisible',60)
if mode=='mp':
    qa.wait('parent.PcMultiplayerSession.phase==="game"&&parent.document.querySelector("#loading-cover").hidden',90)
    qa.wait('PcMultiplayerNative.state.canIssueOrders&&PcMultiplayerNative.state.worldReady',45)
else:
    end=time.monotonic()+40
    while qa.h['route']('state')['loadingOverlay'] is not None:
        if time.monotonic()>end:raise RuntimeError('Native loading cover remains')
        time.sleep(.2)
expectedUnit=1 if '--unit1'in sys.argv else 2
check('saved native menu/unit preferences',qa.evaluate('WarzoneLanguageAndroid.menuItemSize()')==level and qa.evaluate('WarzoneLanguageAndroid.unitVisualScale()')==expectedUnit,{'menu':level,'worldUnit':expectedUnit})
if mode=='maze' and qa.evaluate('QuickTowers.report().snapshot.phase==="escort-briefing"'):
    qa.tap('#escort-briefing button',True);qa.wait('QuickTowers.report().snapshot.phase!=="escort-briefing"')
def open_build():
    qa.evaluate('QuickTowers.commandWheelAction('+json.dumps('t1'if mode=='quick'else'build')+')'if tier else '__warzoneCommands.open("build")')
    qa.wait(opened+(''if tier else'&&!__warzoneCommands.report().selectingTrucks'))
if not resume and '--resume-open'not in sys.argv:open_build()
LIST='#quick-towers-structures'if tier else'#wt-sidebar-catalogue'
CARDS='.defence-row'if tier else':scope>button';PANEL='#quick-towers-picker'if tier else'#wt-build-sidebar';TRACK='.wt-tier-grid-track'if tier else'#wt-catalogue-track'
def geometry():
    return qa.evaluate('''(()=>{const d=parent.document,l=d.querySelector(LIST),r=e=>e.getBoundingClientRect().toJSON(),cards=[...l.querySelectorAll(CARDS)];return {viewport:[parent.innerWidth,parent.innerHeight],panel:r(d.querySelector(PANEL)),list:r(l),level:l.dataset.menuItemSize,row:parseFloat(getComputedStyle(l).gridAutoRows),columns:getComputedStyle(l).gridTemplateColumns,scroll:l.scrollTop,scrollHeight:l.scrollHeight,clientHeight:l.clientHeight,track:{hidden:d.querySelector(TRACK).hidden,width:r(d.querySelector(TRACK)).width},cards:cards.map(e=>({rect:r(e),id:(e.querySelector('[data-build]')||e).dataset.build,text:e.textContent,preview:e.querySelector('[data-wz-unit-preview]')?r(e.querySelector('[data-wz-unit-preview]')):null,ready:e.querySelector('[data-wz-unit-preview]')?.dataset.previewState})),snapshot:window.QuickTowers?.report()?.snapshot||__warzoneCommands.report().snapshot}})()'''.replace('LIST',json.dumps(LIST)).replace('CARDS',json.dumps(CARDS)).replace('PANEL',json.dumps(PANEL)).replace('TRACK',json.dumps(TRACK)))
def inspect(label):
    qa.wait('(()=>{const l=parent.document.querySelector('+json.dumps(LIST)+'),r=l.getBoundingClientRect();return l.querySelectorAll("[data-preview-state=ready]").length>0&&[...l.querySelectorAll("[data-wz-unit-preview]")].filter(e=>{const b=e.getBoundingClientRect();return b.top>=r.top-1&&b.bottom<=r.bottom+1}).every(e=>e.dataset.previewState==="ready")})()',45)
    g=save(mode+'-'+str(level)+'-'+label,geometry());p=g['panel'];v=g['viewport'];cards=g['cards'];l=g['list'];visible=[c for c in cards if c['rect']['y']>=l['y']-1 and c['rect']['bottom']<=l['bottom']+1]
    check(label+' actual selected level',int(g['level'])==level,g['level'])
    check(label+' panel within viewport',p['x']>=0 and p['right']<=v[0]+1 and p['top']>=0 and p['bottom']<=v[1]+1,p)
    check(label+' complete visible pictures',bool(visible) and all(c['ready']=='ready' and c['preview']['height']>24 for c in visible),{'visible':len(visible),'firstPicture':visible[0]['preview']if visible else None})
    if level==5:check(label+' approved two by two',len(cards)>=4 and abs(cards[0]['rect']['y']-cards[1]['rect']['y'])<1 and cards[3]['rect']['bottom']<=l['bottom']+1)
    if level==10:check(label+' largest full-height card',abs(cards[0]['rect']['height']-l['height'])<=2 and abs(cards[0]['rect']['x']-cards[1]['rect']['x'])<1)
    check(label+' thin overflow indication',g['scrollHeight']<=g['clientHeight']+2 or not g['track']['hidden'] and 2<=g['track']['width']<=4,g['track'])
    qa.capture(mode+'-'+str(level)+'-'+label);return g
g=geometry()if resume else inspect('build')
if not resume and g['scrollHeight']>g['clientHeight']+20:
    r=g['list'];png=qa.adb('exec-out','screencap','-p');w,h=struct.unpack('>II',png[16:24]);v=g['viewport'];factor=w/v[0];x=(r['x']+r['width']*.35)*factor;a=(r['bottom']-20)*h/v[1];b=(r['y']+20)*h/v[1]
    if mode=='mp':
        view=qa.h['route']('mp-state');factor=qa.evaluate('parent.devicePixelRatio')*view['scale'];x=view['x']+(r['x']+r['width']*.35)*factor;a=view['y']+(r['bottom']-20)*factor;b=view['y']+(r['y']+20)*factor
    qa.adb('shell','input','swipe',str(round(x)),str(round(a)),str(round(x)),str(round(b)),'600')
    qa.wait('parent.document.querySelector('+json.dumps(LIST)+').scrollTop>5',12);after=geometry()
    if tier:
        beforeStock=g['snapshot']['escort']['builds']if mode=='maze'else g['snapshot']['buildsLeft'];afterStock=after['snapshot']['escort']['builds']if mode=='maze'else after['snapshot']['buildsLeft'];check('physical scroll retains native stock',beforeStock==afterStock)
    check('physical scroll preserves card dimensions',abs(after['cards'][0]['rect']['height']-g['cards'][0]['rect']['height'])<1)
    qa.capture(mode+'-'+str(level)+'-scrolled')
    qa.evaluate('parent.document.querySelector('+json.dumps(LIST)+').scrollTop=0')
selector=LIST+' .defence-row .defence-build'if tier else LIST+'>button:first-child'
if tier:
    qa.tap(selector,True);check('physical defence selection',qa.evaluate('!!QuickTowers.report().selectedStructure||!!parent.document.querySelector(".defence-build[aria-pressed=true]")'))
    expected=qa.evaluate('JSON.parse(parent.document.querySelector('+json.dumps(LIST+' .defence-row [data-wz-unit-preview]')+').dataset.wzUnitPreview).structure')
    qa.tap(LIST+' .defence-row .defence-info',True);qa.wait('__warzoneIntelligence.isOpen()')
    qa.wait('!!parent.document.querySelector(".wt-intel-building-model [data-preview-state=ready]")',30)
    check('per-card Info opens correct native report',qa.evaluate('__warzoneIntelligence.report().selectedId')=='R-QuickIntel-'+expected)
    check('Info covers picker',qa.evaluate('!parent.document.querySelector("#quick-towers-picker").getBoundingClientRect().height'))
    qa.capture(mode+'-'+str(level)+'-info');qa.tap('#wt-intelligence-panel .cw-panelclose',True);qa.wait('!__warzoneIntelligence.isOpen()')
else:
    expected=qa.evaluate('parent.document.querySelector('+json.dumps(selector)+').dataset.build');qa.tap(selector,True)
    qa.wait('__warzoneCommands.report().placement==='+json.dumps(expected),20)
    check('physical card reaches native build selection',True,expected)
for n in range(2):
    close='.cw-quick-picker-close'if mode=='quick'else'.cw-maze-picker-close'if mode=='maze'else'#wt-build-sidebar .cw-inline-close'
    qa.tap(close,True);qa.wait('!('+opened+')')
    open_build();check('direct close/reopen '+str(n+1),True)
inspect('reopened')
print('MODE MENU CHECK COMPLETE '+mode,flush=True)
