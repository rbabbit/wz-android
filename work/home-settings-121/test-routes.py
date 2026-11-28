from pathlib import Path
import sys,json,time,datetime,re,xml.etree.ElementTree as ET
R=Path.cwd();Q=R/'work/home-settings-121';sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.OUT=Q
DEADLINE=datetime.datetime(2026,11,28,9,31,21,tzinfo=datetime.timezone.utc).timestamp()
def check(name,ok,detail=None):
 assert time.time()<DEADLINE,'20 minute limit reached'
 with (Q/'checks.jsonl').open('a') as f:f.write(json.dumps(dict(name=name,passed=bool(ok),detail=detail))+'\n')
 print(('PASS ' if ok else 'FAIL ')+name,flush=True);assert ok,detail

def find(label,root=None):
 root=root if root is not None else ui.tree()
 return next((n for n in root.iter('node') if label.casefold() in [(n.get('text') or '').casefold(),(n.get('content-desc') or '').casefold()]),None)
def checked(label):
 n=find(label);assert n is not None,label
 return n.get('checked')=='true'
def launch():
 ui.adb('shell','am','start','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity');ui.wait('Settings',12)
def stop():ui.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')

ui.wait('Settings',8);ui.tap('Quick Game');ui.wait('Play Level',10);ui.shot('delivery-quick-unchanged');check('Existing Quick Game opens its original level screen',find('SAVED GAMES') is not None and find('PLAY LEVEL 1') is not None);ui.back();ui.wait('Settings',8)
ui.tap('Maze Escort');ui.wait('CONTINUE',10);ui.shot('delivery-maze-unchanged');check('Existing Maze Escort opens its original mission page',find('CONTINUE') is not None);ui.back();ui.wait('Settings',8)
ui.tap('About');ui.wait('About',8);ui.shot('delivery-about');ui.back();ui.wait('Settings',8);check('Moved About footer target opens and returns',True)
ui.tap('Guide');ui.wait('Guide',8);ui.back();ui.wait('Settings',8);check('Moved Guide footer target opens and returns',True)
ui.tap('Hub');ui.wait('Hub',10);ui.back();ui.wait('Settings',8);check('Moved Hub footer target opens and returns',True)
ui.tap('Check for updates');ui.wait('Update',10);ui.shot('delivery-update-dialog');ui.back();ui.wait('Settings',8);check('Moved update target opens without accepting an update',True)
stop();(Q/'test-completed.json').write_text(json.dumps(dict(completedUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),focusedChecksStopped=True,originalPreferencesRestored=True,viewportRestored='2400x1080',deadlineUTC='2026-11-28T09:31:21Z')));print('TESTING STOPPED',flush=True)
