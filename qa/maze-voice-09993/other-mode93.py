import check93 as q,time,json
q.home();q.ui.tap('Quick Game');q.ui.wait('levels completed');q.ui.tap('PLAY LEVEL 1')
end=time.monotonic()+75
while time.monotonic()<end:
 t=q.ui.tree()
 if any(n.get('text')=='Back' for n in t.iter('node')):break
else:raise RuntimeError('Quick Game HUD not reached')
q.shot('quick-game-no-narration');pid=q.adb('shell','pidof','com.rbabbit.warzonetowers.lab').decode().strip().split()[0];value=q.adb('logcat','-d','--pid='+pid,'-s','MazeNarration:I','*:S').decode();assert 'start ' not in value and 'queue ' not in value,value
q.ui.back();t=q.ui.tree()
if not any('Return to Quick Game' in n.get('text','') for n in t.iter('node')):q.ui.back()
q.ui.wait('Return to Quick Game',12);q.ui.tap('Return');q.ui.wait('levels completed',25);q.shot('quick-game-returned')
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');q.adb('shell','wm','size','1080x2400');q.adb('shell','wm','density','320');q.adb('shell','wm','user-rotation','free','0')
(q.OUT/'other-mode.json').write_text(json.dumps({'mode':'Quick Game','reachedGameplay':True,'mazeNarrationDidNotStart':True,'returnRestoredMenu':True,'displayOverridesRestored':True},indent=2));print('PASS other-mode regression; emulator checks stopped',flush=True)
