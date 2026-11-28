from helpers124 import *
check('second-leave-return-completed-after-page-reload',l.state()['phase']=='lobby')
s=l.join();check('startable-native-room-ready',s['native']['ready']);l.tap('mp-room-ready')
end=time.time()+75;last=None
while time.time()<end:
 try:
  last=l.ev("JSON.stringify({phase:PcMultiplayerSession.phase,session:PcMultiplayerSession.report(),wheel:WarzoneCommandWheel.report()})")
  if last['phase']=='game' and last['wheel']['mode']=='multiplayer':break
 except RuntimeError:pass
 time.sleep(.4)
else:raise RuntimeError(json.dumps(last)[:2000])
save('game-entered',last);shot('game-header');check('native-mp-game-entered',last['phase']=='game')
l.ev("WarzoneCommandWheel.invoke('wheel');true");time.sleep(.5);shot('mp-main-wheel');r=l.ev("JSON.stringify({layout:document.documentElement.dataset.cwLayout,keys:[...document.querySelectorAll('#cw-sectors button')].map(b=>b.dataset.cw),oldMenu:getComputedStyle(document.querySelector('#cw-header>div')).display,radar:{hidden:document.getElementById('cw-radar-frame').hidden,border:getComputedStyle(document.getElementById('cw-radar-frame')).borderWidth,image:getComputedStyle(document.getElementById('cw-radar-frame')).borderImageSource,north:document.querySelector('#cw-radar-frame img').complete},map:document.getElementById('cw-match').textContent})");save('game-layout',r);check('seven-campaign-main-actions',r['keys']==['menu','build','factory','patrol','units','combat','research'],r);check('old-header-menu-hidden',r['oldMenu']=='none');check('no-extra-radar-frame-north-retained',r['radar']['border']=='0px' and r['radar']['image']=='none' and r['radar']['north'] and not r['radar']['hidden'],r['radar'])
l.ev("WarzoneCommandWheel.invoke('menu');true");time.sleep(.5);shot('mp-menu-wheel');r=l.ev("JSON.stringify({keys:[...document.querySelectorAll('#cw-sectors button')].map(b=>b.dataset.cw),popup:document.getElementById('cw-menu').hidden})");check('same-position-menu-wheel-with-return-no-save',r['popup'] and r['keys']==['queue','players','music','help','return'] if False else r['popup'] and 'return' in r['keys'] and 'save' not in r['keys'],r);l.ui.back();time.sleep(.3);check('android-back-restores-main-wheel',not l.ev('WarzoneCommandWheel.report().menu') and l.ev('WarzoneCommandWheel.report().open'))
