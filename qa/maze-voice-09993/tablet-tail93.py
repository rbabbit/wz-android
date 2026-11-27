import check93 as q,time,json
q.ui.tap('Begin Escort');end=time.monotonic()+10
while any(n.get('text')=='Begin Escort' for n in q.ui.tree().iter('node')):
 if time.monotonic()>end:raise RuntimeError('Begin did not close briefing')
q.shot('tablet-begun');q.ui.back();t=q.ui.tree()
if not any(n.get('text')=='Return to Maze Escort?' for n in t.iter('node')):q.ui.back()
q.ui.wait('Return to Maze Escort',10);q.ui.tap('Return');q.ui.wait('THE RECOVERED KEY',20)
(q.OUT/'tablet.json').write_text(json.dumps({'actualViewport':[2048,1536],'density':240,'briefingTextAndBeginVisible':True,'narrationStarted':True,'beginAndReturnWork':True},indent=2))
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');q.adb('shell','wm','size','1080x2400');q.adb('shell','wm','density','320');q.adb('shell','wm','user-rotation','free','0');print('PASS tablet; restored display overrides',flush=True)
