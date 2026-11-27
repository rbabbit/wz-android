import sys,json,time,importlib,re,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));import probe
c=importlib.import_module('check-screens');ui=c.ui
def save(name,value):
    (c.OUT/(name+'.json')).write_text(json.dumps(value,indent=2));ui.shot(name);print(name,flush=True)
def leave(expected):
    ui.back();ui.wait('Return');ui.tap('Return');ui.wait(expected)
try:
    c.home();ui.tap('Quick Game');ui.wait('PLAY LEVEL 1');ui.tap('PLAY LEVEL 1')
    r=probe.wait("(()=>{const r=window.QuickTowers?.report?.();return r?.snapshot?.phase==='build'?r:null})()",100)
    ui.wait('Next Wave');ui.tap('Next Wave',True)
    r=probe.wait("(()=>{const r=window.QuickTowers.report();return r.snapshot.phase==='active'&&r.snapshot.wave===1?r:null})()",30);save('final-quick-wave1',r);leave('levels completed');ui.back();c.home()
    ui.tap('Maze Escort');ui.wait('THE RECOVERED KEY');ui.tap('CONTINUE')
    probe.wait("(()=>{const r=window.QuickTowers?.report?.();return r?.snapshot?.phase==='escort-briefing'?r:null})()",110);ui.wait('Begin Escort');ui.shot('final-maze-briefing');ui.tap('Begin Escort');ui.wait('Convoy 1×')
    before=probe.evaluate('window.QuickTowers.report()');ui.tap('Convoy 1×')
    after=probe.wait("(()=>{const r=window.QuickTowers.report();return r.snapshot.escort.pace===2?r:null})()",15)
    tiles=json.dumps([d['tile'] for d in before['snapshot']['escort']['convoy']]);moved=probe.wait("(()=>{const r=window.QuickTowers.report();return r.snapshot.escort.convoy.some((d,i)=>JSON.stringify(d.tile)!==JSON.stringify(("+tiles+")[i]))?r:null})()",20)
    save('final-maze-motion',{'before':before,'after2x':after,'moved':moved});leave('THE RECOVERED KEY');ui.tap('SELECT MISSION');ui.wait('START MISSION')
    tree=probe.request('native-tree',activity='main')['tree'];missions=[n['text'] for n in tree['nodes'] if re.match(r'^\d+  ',n.get('text',''))];assert len(missions)==15,missions;save('final-maze-fifteen-missions',missions);ui.back();ui.back();c.home()
    ui.tap('FFA');ui.wait('START FFA');ui.tap('Select Game Map and bots');ui.wait('Search maps');ui.tap('Search maps by name or author');ui.adb('shell','input','text','a_maze');ui.back();ui.wait('Play a_maze');ui.tap('Play a_maze')
    r=probe.wait("(()=>{const r=window.__warzoneFfa?.report?.();return r?.snapshot?.mapName==='a_maze'&&r.snapshot.gameTime>5000?r:null})()",120);assert r['snapshot']['gameType']=='teams';save('final-maps-team-game',r);leave('Search maps');ui.back();ui.back();c.home()
except Exception:
    ui.shot('final-extra-failure');traceback.print_exc();raise
finally:
    elapsed=time.monotonic()-c.START;c.budget['usedSeconds']+=elapsed;c.budget['stages'].append({'name':'Final APK Quick Wave1, Maze briefing 2x motion 15 entries, Maps team match','seconds':elapsed});(c.OUT/'test-budget.json').write_text(json.dumps(c.budget,indent=2))
