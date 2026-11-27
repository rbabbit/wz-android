import sys,json,time
sys.path.insert(0,'qa/notifications-live-100');import check100 as q,fastqa as f
print(q.evaluate("(()=>{let b=[...document.querySelectorAll('#world-header button')].find(x=>x.textContent.startsWith('Convoy'));b.id='qa-real-pace';return JSON.stringify({label:b.textContent,phase:document.getElementById('warzone-game-frame').contentWindow.QuickTowers.report().snapshot.phase});})()"));f.tap('#qa-real-pace')
end=time.monotonic()+100
while time.monotonic()<end:
 r=q.evaluate("(()=>{const s=document.getElementById('warzone-game-frame').contentWindow.QuickTowers.report().snapshot;return JSON.stringify({phase:s.phase,escort:s.escort,radioText:document.getElementById('escort-radio').innerText,hidden:document.getElementById('escort-radio').hidden});})()")
 if not r['hidden']:
  q.shot('48-final-compact-maze-radio');(q.O/'final-maze-radio.json').write_text(json.dumps(r,indent=2));print('Actual native mission radio captured',flush=True);break
 time.sleep(.4)
else:print('No radio within observation window',flush=True);(q.O/'maze-wait-state.json').write_text(json.dumps(r,indent=2))
