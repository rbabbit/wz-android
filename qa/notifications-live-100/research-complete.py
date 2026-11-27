import sys,time,json
sys.path.insert(0,'qa/notifications-live-100');import check100 as q
base=q.evaluate("document.getElementById('warzone-game-frame').contentWindow.__blockNightResearch.report().completedEvents");end=time.monotonic()+100
while time.monotonic()<end:
 r=q.evaluate("JSON.stringify(document.getElementById('warzone-game-frame').contentWindow.__blockNightResearch.report())")
 if r['completedEvents']>base:q.shot('23-real-towers-research-completion');(q.O/'real-towers-research-completion.json').write_text(json.dumps(r,indent=2));print('Actual Towers research completion captured',flush=True);break
 time.sleep(.3)
else:print('Research observation window elapsed',flush=True);(q.O/'research-last.json').write_text(json.dumps(r,indent=2))
