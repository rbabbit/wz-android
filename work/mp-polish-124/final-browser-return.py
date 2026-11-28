from helpers124 import *
l.ev("WarzoneCommandWheel.invoke('menu');true");time.sleep(.3);l.ev("WarzoneCommandWheel.invoke('return');true");l.ui.tap('Stay');check('FINAL-in-game-return-stay-keeps-match',l.ev("PcMultiplayerSession.phase==='game'"));l.ev("WarzoneCommandWheel.invoke('menu');true");time.sleep(.3);l.ev("WarzoneCommandWheel.invoke('return');true");l.ui.tap('Return')
end=time.time()+18
while time.time()<end:
 try:
  if l.state()['phase']=='lobby' and not l.ev('PcLobbyUi.snapshot().loading'):break
 except RuntimeError:pass
 time.sleep(.2)
else:raise RuntimeError('Return did not restore browser')
check('FINAL-game-return-restores-native-browser',True)
# A lexical capture avoids a recursive wrapper when a QA script is re-run.
l.ev("(()=>{const original=window.fetch;window.qa124Network=[];window.fetch=function(...a){qa124Network.push({url:String(a[0]),at:Date.now()});return original.apply(this,a)};window.qa124Restore=()=>window.fetch=original;return true})()")
for i in range(2):
 before=l.ev('qa124Network.length');l.ui.tap('REFRESH');end=time.time()+24
 while time.time()<end:
  if l.ev('qa124Network.length')>before and not l.ev('PcLobbyUi.snapshot().loading'):break
  time.sleep(.2)
 s=l.ev('JSON.stringify({requests:qa124Network.length,state:PcLobbyUi.snapshot()})');save('final-actual-refresh-'+str(i),s);check('FINAL-clean-refresh-request-'+str(i),s['requests']>before);check('FINAL-clean-refresh-success-'+str(i),not s['state']['error'],s['state']['error'])
 if i==0:l.ui.tap('Hide empty')
check('FINAL-clean-filter-known-occupied',l.ev('PcLobbyUi.snapshot().hideEmpty && PcLobbyUi.selectListings(PcLobbyUi.snapshot().games,true).every(g=>Number.isInteger(g.players.current)&&g.players.current>0)'))
shot('delivery-browser');l.ui.tap('Hide empty');l.ev('qa124Restore();true');check('FINAL-filter-off-restores-list',not l.ev('PcLobbyUi.snapshot().hideEmpty'));save('final-browser-state',l.ev('JSON.stringify(PcLobbyUi.snapshot())'))
