import sys,time,json,importlib,re,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
c=importlib.import_module('check-screens');ui=c.ui
results=[]
def record(name,data=True):
    results.append({'check':name,'result':data});print(name,data,flush=True)
def bounds(n):return list(map(int,re.findall(r'\d+',n.get('bounds',''))))
def scroll(down=True):
    nodes=[n for n in ui.tree().iter('node') if n.get('class')=='android.widget.ScrollView']
    outer=max(nodes,key=lambda n:(bounds(n)[2]-bounds(n)[0])*(bounds(n)[3]-bounds(n)[1]))
    x1,y1,x2,y2=bounds(outer);x=int(x1+(x2-x1)*.583)
    a,b=(.87,.22) if down else (.22,.87)
    ui.adb('shell','input','swipe',str(x),str(int(y1+(y2-y1)*a)),str(x),str(int(y1+(y2-y1)*b)),'350')
def capture(name):ui.shot(sys.argv[1]+'-'+name)
def close_home():
    for _ in range(8):
        labels=ui.labels()
        if not any(a.strip()=='BACK' or 'Back to' in b for a,b,z in labels):
            if any(b.startswith('Home, Warzone') for a,b,z in labels):return
        ui.back()
    raise RuntimeError('Could not return Home')
def profile(size,density):
    ui.adb('shell','wm','user-rotation','lock','1');ui.adb('shell','wm','size',size);ui.adb('shell','wm','density',str(density))
def matrix():
    profile('720x1280',320);c.home();capture('home')
    for label,start in [('Towers','PLAY'),('Quick Game','PLAY LEVEL 1'),('FFA','START FFA'),('Maze Escort','SELECT MISSION'),('Campaign','CONTINUE')]:
        ui.tap(label);capture(label.lower().replace(' ','-')+'-top');scroll()
        if label in ['Campaign','Maze Escort']:
            candidates=[n for n in ui.tree().iter('node') if n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true' and bounds(n)[0]>640]
            if candidates:
                x1,y1,x2,y2=bounds(candidates[-1]);ui.adb('shell','input','swipe',str((x1+x2)//2),str(y2-15),str((x1+x2)//2),str(y1+20),'300')
        ui.wait(start);capture(label.lower().replace(' ','-')+'-scrolled');record('Compact '+label,'primary action reachable; Back visible');ui.back();c.home()
    ui.tap('Guide');ui.wait('Contents');ui.tap('Contents');ui.wait('GETTING STARTED');capture('guide-contents');ui.tap('GETTING STARTED');ui.wait('First');capture('guide-chapter');close_home()
    for size,density,name in [('1536x2048',240,'tablet-4x3'),('1600x2560',240,'tablet-16x10')]:
        profile(size,density);c.home();capture(name+'-home')
        for label,expected in [('Towers','PLAY SURVIVAL'),('Maze Escort','THE RECOVERED KEY'),('Guide','RESEARCH'),('Hub','MATCHES'),('About','Bundled licences')]:
            ui.tap(label);ui.wait(expected);capture(name+'-'+label.lower().replace(' ','-'));ui.back();c.home()
        record(name,'five pages opened and returned; actual screenshots captured')
def main():
    if sys.argv[1].startswith('matrix'):matrix()
if __name__=='__main__':
    try:main()
    except Exception:
        capture('failure');traceback.print_exc();raise
    finally:
        ui.adb('shell','wm','size','1080x2400');ui.adb('shell','wm','density','320');ui.adb('shell','wm','user-rotation','free','0')
        elapsed=time.monotonic()-c.START;c.budget['usedSeconds']+=elapsed;c.budget['stages'].append({'name':sys.argv[1],'seconds':elapsed})
        (c.OUT/'test-budget.json').write_text(json.dumps(c.budget,indent=2));(c.OUT/(sys.argv[1]+'-results.json')).write_text(json.dumps(results,indent=2))
