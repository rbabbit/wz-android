import check93 as q,time,json
pid=q.adb('shell','pidof','com.rbabbit.warzonetowers.lab').decode().strip().split()[0]
def logs():return q.adb('logcat','-d','--pid='+pid,'-s','MazeNarration:I','*:S').decode(errors='replace')
def wait_count(needle,count,seconds):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  v=logs()
  if v.count(needle)>=count:return v
  time.sleep(.4)
 raise RuntimeError('Missing '+needle)
initial=logs().count('start 1/briefing');completed=logs().count('complete 1/briefing')
q.ui.tap('CONTINUE');q.ui.wait('Begin Escort',75);wait_count('start 1/briefing',initial+1,12);q.shot('repeat-briefing')
wait_count('complete 1/briefing',completed+1,35);q.ui.wait('Begin Escort',8);q.shot('briefing-completed-still-waiting')
q.ui.tap('Begin Escort');q.ui.wait('Convoy',12);q.ui.tap('Back');q.ui.wait('Return to Maze Escort',12);q.ui.tap('Return');q.ui.wait('THE RECOVERED KEY',25)
(q.OUT/'repeat-audio.log').write_text(logs());(q.OUT/'repeat.json').write_text(json.dumps({'repeatStartsFreshBriefing':True,'naturalBriefingCompletion':True,'remainsAtBriefingUntilBegin':True,'returnMenu':True,'seeded':False},indent=2));print('PASS repeat and natural completion',flush=True)
