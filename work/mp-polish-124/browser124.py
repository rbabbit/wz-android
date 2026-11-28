from pathlib import Path
import sys,json,time,datetime
R=Path.cwd();Q=R/'work/mp-polish-124';sys.path.insert(0,str(R/'work/mp-room-122'));import live122 as l
l.ui.OUT=Q
l.ui.wait('Multiplayer',12);l.ui.tap('Multiplayer');time.sleep(1)
def save(n,x):(Q/(n+'.json')).write_text(json.dumps(x,indent=2))
save('test-clock',{'start':datetime.datetime.now(datetime.timezone.utc).isoformat(),'minimumMinutes':20})
print(l.ev('JSON.stringify({snapshot:PcLobbyUi.snapshot(),wheel:WarzoneCommandWheel.report()})') if False else 'Browser entered')
l.shot('browser-footer')
# Observe real network calls, while leaving the original fetch/native bridge untouched.
print(l.ev("window.qa124Requests=[];window.qa124Fetch=window.fetch;window.fetch=function(...a){qa124Requests.push({url:String(a[0]),time:Date.now()});return qa124Fetch.apply(this,a)};true"))
l.ui.tap('REFRESH');time.sleep(2);s=l.ev('JSON.stringify({requests:qa124Requests,snapshot:PcLobbyUi.snapshot()})');save('manual-refresh',s);assert len(s['requests'])==1;assert not s['snapshot']['loading'];print('PASS real native footer Refresh issued directory GET')
l.ui.tap('Hide empty');time.sleep(.3);s=l.ev('JSON.stringify({snapshot:PcLobbyUi.snapshot(),visible:PcLobbyUi.selectListings(PcLobbyUi.snapshot().games,true).map(g=>({id:g.id,count:g.players.current}))})');save('hide-enabled',s);assert s['snapshot']['hideEmpty'] and all(x['count']>0 for x in s['visible']);l.shot('browser-hide-empty')
l.ui.tap('REFRESH');time.sleep(2);s=l.ev('JSON.stringify({requests:qa124Requests,snapshot:PcLobbyUi.snapshot()})');save('refresh-filter-enabled',s);assert len(s['requests'])==2 and s['snapshot']['hideEmpty'];print('PASS second fresh Refresh and filter retained')
l.ui.tap('Hide empty');time.sleep(.3);assert not l.ev('PcLobbyUi.snapshot().hideEmpty');l.shot('browser-all-restored');print('PASS native filter on/off')
