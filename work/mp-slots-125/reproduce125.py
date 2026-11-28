from pathlib import Path
import sys,time,json
R=Path.cwd();Q=R/'work/mp-slots-125';sys.path.insert(0,str(R/'work/mp-room-122'));import live122 as l
l.ui.wait('Multiplayer',15);l.ui.tap('Multiplayer');s=l.join();(Q/'before-native.json').write_text(json.dumps(s,indent=2));l.tap('mp-room-team');l.ui.OUT=Q;l.shot('before-android-picker');l.ui.back();print('Reproduced native Android team picker; actual room is ready')
