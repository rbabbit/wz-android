from pathlib import Path
import sys,time,json,atexit
R=Path.cwd();Q=R/'qa/maze-voice-09993';sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.OUT=Q;start=time.monotonic();b={'limitSeconds':1200,'stages':[{'stage':'manual screenshot/signal review allowance','seconds':60}]}
try:
 ui.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');ui.adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity');ui.wait('Home, Warzone',25);ui.tap('Maze Escort');ui.wait('THE RECOVERED KEY');ui.shot('before-maze-menu');ui.tap('CONTINUE');ui.wait('Begin Escort',70);ui.shot('before-briefing');ui.adb('shell','dumpsys','audio');print('Captured actual .92 silent briefing',flush=True)
finally:
 b['stages'].append({'stage':'prechange actual .92 menu and briefing audit','seconds':time.monotonic()-start});b['usedSeconds']=sum(s['seconds'] for s in b['stages']);(Q/'budget.json').write_text(json.dumps(b,indent=2))
