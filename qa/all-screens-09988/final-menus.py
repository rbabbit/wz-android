import sys,time,json,importlib,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));c=importlib.import_module('check-screens');ui=c.ui
def cap(name,expected):
    root=ui.tree();assert any(expected.lower() in (n.get('text','')+' '+n.get('content-desc','')).lower() for n in root.iter('node')),name
    (c.OUT/('final8-'+name+'.xml')).write_bytes(ET.tostring(root));(c.OUT/('final8-'+name+'.png')).write_bytes(ui.adb('exec-out','screencap','-p'));print('final8',name,flush=True)
def home():ui.wait('Home, Warzone 2100 version 0.99.88')
try:
    home();cap('home','Home, Warzone')
    for label,expected in [('Campaign','NEW CAMPAIGN'),('Quick Game','levels completed'),('Maze Escort','THE RECOVERED KEY'),('Multiplayer','Player name'),('Guide','FIELD GUIDE'),('Hub','MATCHES'),('About','Bundled licences')]:
        ui.tap(label);cap(label.lower().replace(' ','-'),expected);ui.back();home()
    ui.tap('Towers');cap('towers','PLAY SURVIVAL');ui.tap('Play Survival, choose a map');cap('survival','PLAY SURVIVAL');ui.back();ui.tap('Rewards',True);cap('rewards','crystals');ui.back();ui.tap('Open saved games on this phone');cap('saves','SAVED GAMES');ui.back();ui.back();home()
    ui.tap('FFA');cap('ffa','START FFA');ui.tap('Open single-player Challenge maps');cap('challenge','PLAY CHALLENGE');ui.back();ui.tap('Select Game Map and bots');cap('maps','Search maps');ui.back();ui.back();home()
    ui.tap('Settings');cap('settings','Music on');ui.tap('PLAY GAMES');cap('play-games','PLAY GAMES');ui.back();home();cap('home-restored','Home, Warzone')
finally:
    elapsed=time.monotonic()-c.START;c.budget['usedSeconds']+=elapsed;c.budget['stages'].append({'name':'Exact delivery8 all main and nested menu journey without instrumentation','seconds':elapsed});(c.OUT/'test-budget.json').write_text(json.dumps(c.budget,indent=2))
