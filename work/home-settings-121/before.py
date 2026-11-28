from pathlib import Path
import sys,json,datetime
R=Path.cwd();Q=R/'work/home-settings-121';sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.OUT=Q
(Q/'test-budget.json').write_text(json.dumps(dict(startUTC='2026-11-28T09:11:21Z',deadlineUTC='2026-11-28T09:31:21Z',minutesMax=20)))
ui.adb('shell','am','start','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity')
ui.wait('Settings',15);ui.shot('before-home');ui.tap('Settings');ui.wait('Music on',8);ui.shot('before-settings');ui.back();ui.wait('In-game UI',8);ui.tap('In-game UI');ui.wait('Command Wheel',8);ui.shot('before-ui-settings');ui.back()
print('AUDIT CAPTURED')
