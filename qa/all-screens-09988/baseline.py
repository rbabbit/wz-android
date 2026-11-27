"""Read-only screen reproduction on the owned emulator before source edits."""
import json,sys,time,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'qa/war-table-09985'))
import ui
ui.OUT=OUT
START=time.time()

def shot(name):
    root=ui.tree();(OUT/('before-'+name+'.xml')).write_bytes(ET.tostring(root))
    (OUT/('before-'+name+'.png')).write_bytes(ui.adb('exec-out','screencap','-p'))
    print('reproduced',name,flush=True)

def home():
    ui.wait('Home, Warzone 2100 version 0.99.87')
    assert not any(n.get('text','').strip()=='BACK' for n in ui.tree().iter('node'))

def main():
    budget=OUT/'test-budget.json';assert not budget.exists()
    profile={'size':ui.adb('shell','wm','size').decode(),'density':ui.adb('shell','wm','density').decode(),
             'rotation':ui.adb('shell','wm','user-rotation').decode(),'fontScale':ui.adb('shell','settings','get','system','font_scale').decode()}
    (OUT/'original-profile.json').write_text(json.dumps(profile,indent=2))
    home();shot('home')
    for label,expected in [('Campaign','NEW CAMPAIGN'),('Quick Game','levels completed'),('Maze Escort','THE RECOVERED KEY'),
                          ('Multiplayer','Player name'),('Guide','GUIDE'),('Hub','HUB'),('About','ABOUT')]:
        ui.tap(label);ui.wait(expected);shot(label.lower().replace(' ','-'))
        if label=='Maze Escort':
            ui.tap('SELECT MISSION');ui.wait('START MISSION');shot('maze-missions');ui.back()
        ui.back();home()
    ui.tap('Towers');ui.wait('Play Survival');shot('towers')
    ui.tap('Play Survival',True);ui.wait('60 waves');shot('survival');ui.back()
    ui.tap('Rewards',True);ui.wait('Crystals');shot('rewards');ui.back()
    ui.tap('Open saved games on this phone');ui.wait('SAVED GAMES');shot('saves');ui.back();ui.back();home()
    ui.tap('FFA');ui.wait('START FFA');shot('ffa')
    ui.tap('Open single-player Challenge maps');ui.wait('START CHALLENGE');shot('challenge');ui.back()
    ui.tap('Select Game Map and bots');ui.wait('Search maps');shot('maps');ui.back();ui.back();home()
    ui.tap('Settings');ui.wait('Music on');shot('settings');ui.tap('Play Games');ui.wait('PLAY GAMES');shot('play-games');ui.back();home()
    print('baseline complete',flush=True)

if __name__=='__main__':
    try:main()
    finally:
        elapsed=time.time()-START
        (OUT/'test-budget.json').write_text(json.dumps({'targetSeconds':7200,'limitSeconds':10800,
            'usedSeconds':elapsed,'stages':[{'name':'baseline reproduction','seconds':elapsed}]},indent=2))
        print('baseline test seconds',elapsed,flush=True)
