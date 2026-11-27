import sys,json,time,importlib,re,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));import probe
c=importlib.import_module('check-screens');ui=c.ui
def tap_node(n):
    x1,y1,x2,y2=map(int,re.findall(r'\d+',n.get('bounds')));assert x2>x1 and y2>y1;ui.adb('shell','input','tap',str((x1+x2)//2),str((y1+y2)//2))
try:
    if '--continue' not in sys.argv:
        c.home();ui.tap('Guide');ui.wait('GETTING STARTED');ui.tap('GETTING STARTED');ui.wait('First');ui.shot('final-guide-getting-started');ui.back();ui.tap('UNIT DESIGNER');ui.shot('final-guide-unit-designer');ui.back();ui.tap('WEAPONS');ui.wait('Cannon');ui.shot('final-guide-weapons');ui.back()
        field=next(n for n in ui.tree().iter('node') if n.get('class')=='android.widget.EditText');tap_node(field);ui.adb('shell','input','text','cannon');ui.wait('cannon');ui.back();ui.shot('final-guide-search-keyboard-return');import exercise;exercise.close_home();c.home()
    if '--hub' not in sys.argv:
        ui.tap('About');ui.wait('Bundled licences');ui.tap('Bundled licences');ui.wait('Project information');ui.shot('final-about-catalogue');ui.back();ui.wait('Third-party notices');ui.tap('Third-party notices');ui.wait('The following files are licensed');ui.shot('final-about-offline-notices');ui.back();ui.wait('Bundled licences');ui.back();c.home()
    ui.tap('Hub');ui.wait('MATCHES');ui.tap('RANKINGS');ui.shot('final-hub-rankings');assert probe.evaluate('WarzoneHub.report().view','hub')=='rankings';ui.tap('MATCHES');ui.wait('Watch Replay')
    enabled=[n for n in ui.tree().iter('node') if (n.get('text')=='Watch Replay' or n.get('content-desc','').lower().startswith('watch replay on')) and n.get('enabled')=='true' and list(map(int,re.findall(r'\d+',n.get('bounds'))))[2]>0];assert enabled;tap_node(enabled[0]);print('Opened actual public match replay',flush=True)
    end=time.monotonic()+100
    while time.monotonic()<end:
        r=probe.evaluate("document.getElementById('hub-replay-frame')?.contentWindow.HubReplay?.report?.()",'hub')
        if r and r.get('ready') and r.get('presented3d'):break
        if r and r.get('timedOut'):raise RuntimeError(str(r))
        time.sleep(.4)
    else:raise RuntimeError('Replay not ready: '+str(r))
    (c.OUT/'final-hub-replay-native.json').write_text(json.dumps(r,indent=2));ui.shot('final-hub-replay');print('Replay ready',r['frames'],r['presented3d'],flush=True);ui.back();ui.wait('MATCHES');assert not probe.evaluate('WarzoneHub.report().replayActive','hub');ui.back();c.home()
except Exception:
    ui.shot('readers-failure');traceback.print_exc();raise
finally:
    elapsed=time.monotonic()-c.START;c.budget['usedSeconds']+=elapsed;c.budget['stages'].append({'name':'Final Guide chapters search, About notices, Hub rankings replay and Back','seconds':elapsed});(c.OUT/'test-budget.json').write_text(json.dumps(c.budget,indent=2))
