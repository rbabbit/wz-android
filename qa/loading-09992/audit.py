from pathlib import Path
import sys,time,json,subprocess
R=Path.cwd();Q=R/'qa/loading-09992';sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.OUT=Q
(Q/'test-start.json').write_text(json.dumps({'monotonic':time.monotonic(),'limitSeconds':900}))
ui.adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity')
ui.wait('Home, Warzone',20);ui.tap('Maze Escort');ui.wait('THE RECOVERED KEY');print(ui.labels());ui.shot('before-maze-menu')
