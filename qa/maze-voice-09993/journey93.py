import check93 as q,time,json

def logs():
 pid=q.adb('shell','pidof','com.rbabbit.warzonetowers.lab').decode().strip().split()[0]
 return q.adb('logcat','-d','--pid='+pid,'-s','MazeNarration:I','*:S').decode(errors='replace')
def waitlog(needle,seconds=25):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  value=logs()
  if needle in value:return value
  time.sleep(.4)
 raise RuntimeError('Missing audio event: '+needle+'\n'+logs())
try:
 q.home();q.ui.tap('Maze Escort');q.ui.wait('THE RECOVERED KEY');q.ui.tap('CONTINUE');q.ui.wait('Begin Escort',75);q.shot('mission1-briefing')
 waitlog('start 1/briefing');q.adb('shell','input','keyevent','3');waitlog('pause 1/briefing',8)
 q.adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity');q.ui.wait('Begin Escort',15);waitlog('resume 1/briefing',8);q.shot('mission1-resumed')
 q.ui.tap('Begin Escort');q.ui.wait('Convoy',12);waitlog('stop 1/briefing',8);q.shot('mission1-begun')
 print(q.ui.labels(),flush=True)
 try:q.ui.tap('Convoy speed 1×');q.ui.wait('Convoy 2×',8)
 except RuntimeError:print('Speed selection unavailable; keep normal game pace',flush=True)
 # Start now if the normal preparation countdown is still active.
 t=q.ui.tree()
 for n in t.iter('node'):
  if n.get('text','').startswith('Start escort'):
   q.ui.tap(n.get('text'));break
 waitlog('start 1/radio-01',120);q.shot('mission1-first-radio');waitlog('complete 1/radio-01',20)
 q.ui.tap('Back');q.ui.wait('Return to Maze Escort',12);q.shot('mission1-return-dialog');q.ui.tap('Cancel');q.ui.wait('Convoy',12);q.ui.tap('Build');q.shot('mission1-cancel-input')
 q.ui.tap('Back');q.ui.wait('Return to Maze Escort',12);q.ui.tap('Return');q.ui.wait('THE RECOVERED KEY',25);q.shot('mission1-returned')
 (q.OUT/'normal-journey-audio.log').write_text(logs());(q.OUT/'normal-journey.json').write_text(json.dumps({'actualMission':1,'briefingStarted':True,'backgroundPauseResume':True,'beginStopsBriefing':True,'firstNativeRadioStartedAndCompleted':True,'cancelRestoresInput':True,'returnStopsAndRestoresMenu':True,'seeded':False},indent=2));print('PASS normal mission1 journey',flush=True)
except Exception:
 try:q.shot('normal-journey-failure');(q.OUT/'normal-journey-audio.log').write_text(logs());print(q.ui.labels(),flush=True)
 except Exception:pass
 raise
