import sys,json,time,importlib,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));import probe
c=importlib.import_module('check-screens');ui=c.ui
def native(name,controller,mode):
    expr="(()=>{const r=window."+controller+"?.report?.();return r?.snapshot?.gameTime>5000&&r?.snapshot?.mode==="+json.dumps(mode)+"?r:null})()"
    r=probe.wait(expr,120);ui.wait('SAVE',25)
    commands=probe.evaluate('window.__warzoneCommands?.report?.()||null')
    (c.OUT/('final-'+name+'-native.json')).write_text(json.dumps({'controller':r,'orders':commands},indent=2));ui.shot('final-'+name+'-game')
    print(name,'actual native mode',r['snapshot'].get('mode'),'time',r['snapshot'].get('gameTime'),flush=True)
    ui.back();ui.wait('Return');ui.tap('Return')
def home():
    for _ in range(6):
        rows=ui.labels()
        if any(b.startswith('Home, Warzone') for a,b,z in rows) and not any(a.strip()=='BACK' or 'Back to' in b for a,b,z in rows):return
        ui.back()
    raise RuntimeError('Home not restored')
def main():
    c.home();ui.tap('Towers');ui.wait('PLAY SURVIVAL');ui.tap('PLAY');native('towers','__warzoneTowersWaves','tower-defense');home();ui.tap('Towers');ui.wait('PLAY SURVIVAL');ui.tap('Play Survival, choose a map');ui.wait('PLAY SURVIVAL');ui.tap('PLAY SURVIVAL');native('survival','__warzoneTowersWaves','survival');home()
    ui.tap('FFA');ui.wait('START FFA');ui.tap('START FFA');native('ffa','__warzoneFfa','ffa');home()
    ui.tap('FFA');ui.wait('START FFA');ui.tap('Open single-player Challenge maps');ui.wait('PLAY CHALLENGE');ui.tap('PLAY CHALLENGE');native('challenge','__warzoneFfa','challenge');home()
if __name__=='__main__':
    try:main()
    except Exception:
        ui.shot('games-failure');traceback.print_exc();raise
    finally:
        elapsed=time.monotonic()-c.START;c.budget['usedSeconds']+=elapsed;c.budget['stages'].append({'name':'Final candidate 7 Towers Survival FFA Challenge native game-time and return journeys','seconds':elapsed});(c.OUT/'test-budget.json').write_text(json.dumps(c.budget,indent=2))
