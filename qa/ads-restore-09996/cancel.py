import check96 as q
print(q.adb('logcat','-d','-s','MapAds:I','*:S').decode());q.ui.back();q.shot('ad-cancel-prompt');print(q.ui.labels())
