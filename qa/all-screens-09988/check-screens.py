import sys,time,json,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'qa/war-table-09985'))
import ui
ui.OUT=OUT
original_adb=ui.adb
START=time.monotonic()
budget=json.loads((OUT/'test-budget.json').read_text())
def adb(*a,**kw):
    if time.time()>(OUT/'before-home.png').stat().st_mtime+10800-60:raise RuntimeError('Three-hour wall-clock reserve reached')
    if budget['usedSeconds']+time.monotonic()-START>budget['limitSeconds']-180:raise RuntimeError('Test budget reserve reached')
    return original_adb(*a,**kw)
ui.adb=adb
def home():
    ui.wait('Home, Warzone 2100 version 0.99.88')
    assert not any(n.get('text','').strip()=='BACK' for n in ui.tree().iter('node'))
def capture(name):ui.shot(sys.argv[1]+'-'+name)
def screens():
    home();capture('home')
    for label,expected in [('Campaign','NEW CAMPAIGN'),('Quick Game','levels completed'),('Maze Escort','THE RECOVERED KEY'),('Multiplayer','Player name'),('Guide','GUIDE'),('Hub','HUB'),('About','ABOUT')]:
        ui.tap(label);ui.wait(expected);capture(label.lower().replace(' ','-'))
        if label=='Maze Escort':
            ui.tap('SELECT MISSION');ui.wait('START MISSION');capture('maze-missions');ui.back()
        ui.back();home()
    ui.tap('Towers');ui.wait('Play Survival');capture('towers')
    ui.tap('Play Survival',True);ui.wait('60 waves');capture('survival');ui.back()
    ui.tap('Rewards',True);ui.wait('Crystals');capture('rewards');ui.back()
    ui.tap('Open saved games on this phone');ui.wait('SAVED GAMES');capture('saves');ui.back();ui.back();home()
    ui.tap('FFA');ui.wait('START FFA');capture('ffa')
    ui.tap('Open single-player Challenge maps');ui.wait('PLAY CHALLENGE');capture('challenge');ui.back()
    ui.tap('Select Game Map and bots');ui.wait('Search maps');capture('maps');ui.back();ui.back();home()
    ui.tap('Settings');ui.wait('Music on');capture('settings');ui.tap('Play Games');ui.wait('PLAY GAMES');capture('play-games');ui.back();home()
if __name__=='__main__':
    try:
        if '--install' in sys.argv:
            print(adb('install','-r',str(OUT/'candidate-2.apk'),timeout=160).decode(),flush=True)
            adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
            print(adb('shell','monkey','-p','com.rbabbit.warzonetowers.lab','1').decode(),flush=True)
        screens()
    except Exception:
        capture('failure');traceback.print_exc();raise
    finally:
        elapsed=time.monotonic()-START
        budget['usedSeconds']+=elapsed;budget['stages'].append({'name':sys.argv[1],'seconds':elapsed})
        (OUT/'test-budget.json').write_text(json.dumps(budget,indent=2));print('Test stage seconds',elapsed,flush=True)
