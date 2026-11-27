import sys,json,time
sys.path.insert(0,'qa/notifications-live-100');import check100 as q,fastqa as f,cwqa as c
q.ui.wait('Home, Warzone');q.ui.tap('Towers');q.ui.tap('Open saved games on this phone');q.ui.tap('Load QA100 notification combat fixture, EASY · Wave 0 / 15');f.wait("document.getElementById('warzone-game-frame')?.contentWindow?.__warzoneCommands?.report?.().snapshot?.gameTime>70000",85);q.shot('16-delivery-restored-combat');print(q.evaluate("JSON.stringify(document.getElementById('warzone-game-frame').contentWindow.WarzoneNotices.report())"),flush=True)
end=time.monotonic()+35;last=2
while time.monotonic()<end:
 r=q.evaluate("JSON.stringify(document.getElementById('warzone-game-frame').contentWindow.WarzoneNotices.report())")
 if r['nativeEvents']>last:q.shot('17-delivery-real-next-loss');(q.O/'delivery-native-loss.json').write_text(json.dumps(r,indent=2));break
 time.sleep(.4)
print('Delivery combat observation finished',flush=True)
