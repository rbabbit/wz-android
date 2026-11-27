import sys,time,json
sys.path.insert(0,'qa/notifications-live-100');import check100 as q
q.ui.tap('CONTINUE');q.ui.wait('Open saved games on this phone');q.ui.tap('Open saved games on this phone');q.ui.tap('Load QA100 defeat boundary, EASY · Wave 0 / 15');end=time.monotonic()+75
while time.monotonic()<end:
 r=q.evaluate("(()=>{let g=document.getElementById('warzone-game-frame')?.contentWindow;return JSON.stringify({host:g?.__towersHtml?.report?.(),wave:g?.__warzoneTowersWaves?.report?.().snapshot?.phase});})()")
 if r and (r.get('wave')=='defeated' or (r.get('host')or{}).get('result')):q.shot('38-real-native-defeat');print(r,flush=True);break
 time.sleep(.4)
q.shot('39-real-defeat-result');print(q.ui.labels()[-12:])
