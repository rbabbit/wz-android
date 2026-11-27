import sys,time,json
sys.path.insert(0,'qa/notifications-live-100');import check100 as q
q.evaluate("document.getElementById('warzone-game-frame').contentWindow.document.querySelector('canvas').focus();true")
print(q.adb('shell','input','keycombination','113','70').decode());q.shot('03-real-game-speed-console')
q.adb('shell','input','keyevent','68');q.shot('04-real-console-history');q.adb('shell','input','keyevent','68')
print(q.evaluate("JSON.stringify(document.getElementById('warzone-game-frame').contentWindow.QuickTowers.report().snapshot)"))
