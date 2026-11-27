import sys,json,time
sys.path.insert(0,'qa/notifications-live-100');import check100 as q
q.ui.tap('Load QA100 notification combat fixture, EASY · Wave 0 / 15')
end=time.monotonic()+85;last=0;seen=[]
while time.monotonic()<end:
 try:r=q.evaluate("(()=>{let g=document.getElementById('warzone-game-frame')?.contentWindow;return JSON.stringify({ready:g?.__towersHtml?.isActive?.(),notices:g?.WarzoneNotices?.report?.(),clock:g?.__warzoneCommands?.report?.().snapshot?.gameTime});})()")
 except Exception:continue
 if r and r.get('notices',{}).get('nativeEvents',0)>last:
  last=r['notices']['nativeEvents'];seen.append(r);q.shot('14-real-unit-loss-'+str(last));print(r,flush=True)
 if last>=2:break
 time.sleep(.1)
(q.O/'real-combat-losses.json').write_text(json.dumps(seen,indent=2));print('Loss events observed',last,flush=True);q.shot('15-combat-fixture-state')
