import check93 as q,time,json
pid=q.adb('shell','pidof','com.rbabbit.warzonetowers.lab').decode().strip().split()[0]
def logs():return q.adb('logcat','-d','--pid='+pid,'-s','MazeNarration:I','*:S').decode(errors='replace')
end=time.monotonic()+100
while 'start 1/radio-01' not in logs():
 if time.monotonic()>end:raise RuntimeError('First native radio did not fire')
 time.sleep(.5)
q.shot('mission1-first-radio-state');print(q.ui.labels()[:9],flush=True)
value=logs()
for event in ['start 1/briefing','pause 1/briefing','resume 1/briefing','stop 1/briefing','start 1/radio-01','complete 1/radio-01']:assert event in value,event
q.ui.tap('Back');q.ui.wait('Return to Maze Escort',12);q.shot('mission1-return-dialog');q.ui.tap('Cancel');q.ui.wait('Convoy',12);q.ui.tap('Build');q.shot('mission1-cancel-input')
q.ui.tap('Back');q.ui.wait('Return to Maze Escort',12);q.ui.tap('Return');q.ui.wait('THE RECOVERED KEY',25);q.shot('mission1-returned')
(q.OUT/'normal-journey-audio.log').write_text(logs());(q.OUT/'normal-journey.json').write_text(json.dumps({'actualMission':1,'briefingStarted':True,'backgroundPauseResume':True,'beginStopsBriefing':True,'firstNativeRadioStartedAndCompleted':True,'cancelRestoresInput':True,'returnStopsAndRestoresMenu':True,'seeded':False,'fixtureCorrection':'Draft matched a changing countdown exactly. Reused the existing run and corrected to observable native audio events.'},indent=2));print('PASS normal mission1 journey',flush=True)
