import check96 as q,time
q.shot('ad-earned-play');q.ui.tap('aaaaa, 6 players');q.ui.wait('WATCH AD TO PLAY TODAY');q.ui.tap('WATCH AD TO PLAY TODAY');end=time.monotonic()+20
while time.monotonic()<end:
 s=q.adb('shell','dumpsys','activity','activities').decode()
 if 'mResumedActivity' in s and 'AdActivity' in '\n'.join(x for x in s.splitlines() if 'mResumedActivity' in x):break
 time.sleep(.3)
q.ui.back();q.shot('cancel-second-prompt');print(q.ui.labels());print(q.adb('logcat','-d','-s','MapAds:I','*:S').decode())
