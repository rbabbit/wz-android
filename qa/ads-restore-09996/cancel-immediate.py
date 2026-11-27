import check96 as q,time
q.ui.tap('Abandoned, 10 players');q.ui.wait('WATCH AD TO PLAY TODAY');q.ui.tap('WATCH AD TO PLAY TODAY');time.sleep(2);q.ui.back();(q.OUT/'cancel-immediate.png').write_bytes(q.adb('exec-out','screencap','-p'));print(q.adb('logcat','-d','-s','MapAds:I','*:S').decode());print(q.ui.labels())
