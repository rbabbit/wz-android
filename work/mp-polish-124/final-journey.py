from helpers124 import *
# Final exact-APK integrated browser -> room -> native match -> return journey.
assert l.state()['phase']=='lobby'
end=time.time()+12
while l.ev('PcLobbyUi.snapshot().loading') and time.time()<end:time.sleep(.2)
l.ev("window.qa124Count=0;window.qa124OriginalFetch=fetch;window.fetch=(...a)=>{qa124Count++;return qa124OriginalFetch(...a)};true");l.ui.tap('REFRESH');time.sleep(1.2);check('FINAL-native-refresh-new-GET',l.ev('qa124Count')>=1)
l.ui.tap('Hide empty');time.sleep(.3);check('FINAL-filter-only-confirmed-occupied',l.ev('PcLobbyUi.snapshot().hideEmpty && PcLobbyUi.selectListings(PcLobbyUi.snapshot().games,true).every(g=>g.players.current>0)'));shot('final-browser-footer');l.ui.tap('REFRESH');time.sleep(1.2);check('FINAL-refresh-retains-filter-and-fetches',l.ev('qa124Count')>=2 and l.ev('PcLobbyUi.snapshot().hideEmpty'));l.ui.tap('Hide empty')
s=l.join();shot('final-room');check('FINAL-ready-leave-visible',geometry()['leave']['bottom']<=geometry()['size'][1]);l.tap('mp-room-team');l.ui.tap('TB');wait(lambda s:s['native']['players'][0]['team']==1 and s['report']['pending'] is None);l.tap('mp-room-position');l.ui.tap('S2');wait(lambda s:s['native']['localPosition']==1 and s['report']['pending'] is None);check('FINAL-team-and-slot-native-confirmed',True)
l.tap('mp-room-quick-toggle');l.ui.tap('Please wait');wait(lambda s:any('Please wait' in m.get('text','') for m in s['native']['messages']));check('FINAL-native-quickchat',True);l.tap('mp-room-map-toggle');shot('final-map-preview');l.ui.back();l.tap('mp-room-ready')
end=time.time()+80
while time.time()<end:
 r=l.ev("JSON.stringify({phase:PcMultiplayerSession.phase,wheel:WarzoneCommandWheel.report(),mp:document.getElementById('warzone-game-frame')?.contentWindow?.PcMultiplayerState})")
 if r['phase']=='game' and r['mp']['canIssueOrders']:break
 time.sleep(.3)
else:raise RuntimeError('Native game not ready '+json.dumps(r)[:500])
save('final-native-game-entered',r)
def touch(key,shortcut=False):
 selector=('#cw-shortcuts ' if shortcut else '#cw-sectors ')+('[data-cw="'+key+'"]'+('' if shortcut else ' .cw-sector-label'))
 b=l.ev("(()=>{const e=document.querySelector("+json.dumps(selector)+");const r=e.getBoundingClientRect();return JSON.stringify({x:r.x+r.width/2,y:r.y+r.height/2,d:devicePixelRatio})})()");v=l.native();l.ui.adb('shell','input','tap',str(round(v['x']+b['x']*b['d']*v['scale'])),str(round(v['y']+b['y']*b['d']*v['scale'])))
def wheelwait(key):
 end=time.time()+5
 while time.time()<end:
  r=l.ev('JSON.stringify(WarzoneCommandWheel.report())')
  if not r['busy'] and r.get('lastResult',{}).get('key')==key:return r
  time.sleep(.15)
 raise RuntimeError('Wheel action did not complete '+str(r))
touch('wheel',True);time.sleep(.3);shot('final-mp-main-wheel')
r=l.ev("JSON.stringify({keys:[...document.querySelectorAll('#cw-sectors button')].map(e=>e.dataset.cw),map:document.getElementById('cw-match').textContent,oldMenu:getComputedStyle(document.querySelector('#cw-header>div')).display,radar:getComputedStyle(document.getElementById('cw-radar-frame')).borderImageSource,visible:!document.getElementById('cw-radar-frame').hidden,graphics:document.getElementById('warzone-game-frame').contentWindow.PcGraphicsCompatibility})");save('final-game-layout',r);check('FINAL-seven-sector-campaign-wheel',r['keys']==['menu','build','factory','patrol','units','combat','research']);check('FINAL-map-title-survives-match-loading',r['map']=='Sk-Mountain [4P]',r);check('FINAL-old-menu-hidden-extra-radar-frame-removed',r['oldMenu']=='none' and r['radar']=='none' and r['visible']);check('FINAL-software-only-terrain-fallback',r['graphics']['uncompressedTerrain'],r['graphics'])
for key in ['build','build','factory','research']:
 if not l.ev('WarzoneCommandWheel.report().open'):touch('wheel',True)
 touch(key);r=wheelwait(key);check('FINAL-physical-'+key+'-opens-native',r['lastResult']['accepted'],r['lastResult']);shot('final-'+key);l.ui.back();time.sleep(.2)
touch('wheel',True);touch('menu');time.sleep(.3);shot('final-mp-menu-wheel');r=l.ev("JSON.stringify([...document.querySelectorAll('#cw-sectors button')].map(e=>({key:e.dataset.cw,hidden:e.hidden})))");check('FINAL-no-blank-unsupported-menu-sectors',all(not x['hidden'] for x in r) and [x['key'] for x in r]==['queue','players','music','return'],r);l.ui.back();time.sleep(.2);check('FINAL-menu-back-main',l.ev('WarzoneCommandWheel.report().open && !WarzoneCommandWheel.report().menu'));l.ui.back();check('FINAL-close-wheel-keeps-native-game',l.ev("PcMultiplayerSession.phase==='game'"));shot('final-game-clean')
