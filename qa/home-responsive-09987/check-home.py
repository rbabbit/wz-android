"""Home-only real-emulator checks. Single ten-minute window including baseline."""
import json,re,sys,time,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image,ImageChops,ImageStat

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'qa/war-table-09985'))
import ui
ui.OUT=OUT
BUDGET=OUT/'test-budget.json'
APK=OUT/'candidate-1.apk'
COMPONENT='com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity'
HOME='Home, Warzone 2100 version 0.99.87'
BUTTONS={'Single Player','Campaign','Quick Game','FFA','Multiplayer','Towers','Maze Escort',
         'Guide','Hub','About','Check for updates','Settings','Exit'}

def guard():
    s=json.loads(BUDGET.read_text())
    remaining=600-s['usedSeconds']-(time.time()-s['deliveryStarted'])
    if remaining<30:raise RuntimeError('Stop checks and restore original profile within budget')
    return remaining

def record(name,detail):
    p=OUT/'checks.json';checks=json.loads(p.read_text()) if p.exists() else []
    checks.append({'check':name,'detail':detail,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})
    p.write_text(json.dumps(checks,indent=2));print(name,detail,flush=True)

def capture(name):
    guard();root=ui.tree()
    (OUT/(name+'.xml')).write_bytes(ET.tostring(root))
    (OUT/(name+'.png')).write_bytes(ui.adb('exec-out','screencap','-p'))
    return root

def home():
    guard();ui.wait(HOME,10)
    root=ui.tree()
    assert any(n.get('content-desc')==HOME for n in root.iter('node'))
    assert not any(n.get('text','').strip().upper()=='BACK' for n in root.iter('node'))
    return root

def bounds(node):return list(map(int,re.findall(r'\d+',node.get('bounds',''))))

def validate(name,dpi):
    end=time.monotonic()+10
    while time.monotonic()<end:
        if ui.tree().get('rotation') in {'1','3'}:break
    else:raise RuntimeError('Fixture is not physically in landscape orientation')
    home();root=capture(name)
    screenshot=Image.open(OUT/(name+'.png')).convert('RGB');w,h=screenshot.size
    buttons=[n for n in root.iter('node') if n.get('class')=='android.widget.Button']
    labels={n.get('content-desc') for n in buttons}
    assert labels==BUTTONS,(labels,BUTTONS-labels)
    native=[]
    for n in buttons:
        x1,y1,x2,y2=bounds(n)
        assert 0<=x1<x2<=w and 0<=y1<y2<=h,(n.get('content-desc'),[x1,y1,x2,y2],w,h)
        assert (y2-y1)>=48*dpi/160-1,(n.get('content-desc'),y2-y1,dpi)
        assert (x2-x1)>=48*dpi/160-1,(n.get('content-desc'),x2-x1,dpi)
        native.append((n.get('content-desc'),x1,y1,x2,y2))
    for i,a in enumerate(native):
        for b in native[i+1:]:
            assert not (a[1]<b[3]-1 and b[1]<a[3]-1 and a[2]<b[4]-1 and b[2]<a[4]-1),(a,b)
    nonblack=ImageChops.difference(screenshot,Image.new('RGB',screenshot.size)).getbbox()
    assert w>h and nonblack[0]<=1 and nonblack[1]<=1 and nonblack[2]>=w-1 and nonblack[3]>=h-1,(nonblack,screenshot.size)
    record(name,{'pixels':[w,h],'densityDpi':dpi,'nativeButtonCount':len(buttons),
        'minimumTargetDp':round(min(min(a[3]-a[1],a[4]-a[2])/(dpi/160) for a in native),2),
        'nonBlackBounds':nonblack,'remainingSeconds':round(guard(),1)})

def install():
    s=json.loads(BUDGET.read_text());assert 'deliveryStarted' not in s
    s['deliveryStarted']=time.time();BUDGET.write_text(json.dumps(s,indent=2))
    result=ui.adb('install','-r',str(APK),timeout=130).decode()
    assert 'Success' in result,result
    ui.adb('shell','am','start','-n',COMPONENT)
    validate('home-wide-phone',320)

def navigation():
    for label,expected in [('Campaign','NEW CAMPAIGN'),('Quick Game','levels completed'),
            ('FFA','START FFA'),('Towers','Play Survival'),('Maze Escort','THE RECOVERED KEY'),
            ('Multiplayer','Player name'),('Guide','GUIDE'),('Hub','HUB'),('About','ABOUT')]:
        home();ui.tap(label);guard();ui.wait(expected,10)
        root=capture('route-'+label.lower().replace(' ','-'))
        assert any(expected.lower() in (n.get('text','')+' '+n.get('content-desc','')).lower() for n in root.iter('node'))
        ui.back();home();record(label+' / Back','opened existing destination and returned Home')

def compact():
    guard();ui.adb('shell','wm','size','720x1280')
    validate('home-compact-phone',320)
    ui.tap('Maze Escort');ui.wait('THE RECOVERED KEY');ui.back();home()
    ui.tap('Settings');ui.wait('Music on');capture('compact-settings');ui.back();home()
    root=ui.tree();scroll=next(n for n in root.iter('node') if n.get('class')=='android.widget.ScrollView')
    x1,y1,x2,y2=bounds(scroll);x=int(x1+(x2-x1)*.77)
    ui.adb('shell','input','swipe',str(x),str(int(y1+(y2-y1)*.85)),str(x),str(int(y1+(y2-y1)*.17)),'250')
    root=capture('compact-project-story')
    notes=[n for n in root.iter('node') if n.get('content-desc','').startswith('The Project.')]
    assert notes and bounds(notes[-1])[3]-bounds(notes[-1])[1]>80,ui.labels(root)
    assert any(n.get('content-desc')=='Exit' for n in root.iter('node'))
    record('Compact story scroll','Project note is reachable; utility footer stays visible')
    ui.adb('shell','input','swipe',str(x),str(int(y1+(y2-y1)*.17)),str(x),str(int(y1+(y2-y1)*.85)),'250')
    validate('home-compact-restored',320)

def tablets():
    # Tablet-sized overrides follow the headless sensor's portrait state unless
    # the display is rotated explicitly. Do not mistake system letterboxing for Home layout.
    guard();ui.adb('shell','wm','user-rotation','lock','1')
    guard();ui.adb('shell','wm','size','1536x2048');ui.adb('shell','wm','density','240')
    validate('home-tablet-4x3',240)
    ui.tap('Towers');ui.wait('Play Survival');ui.back();home()
    record('4:3 tablet route','Towers and Back')
    guard();ui.adb('shell','wm','size','1600x2560')
    validate('home-tablet-16x10',240)
    ui.tap('Campaign');ui.wait('NEW CAMPAIGN');ui.back();home()
    ui.tap('Check for updates');ui.wait('App updates');capture('tablet-updates');ui.back();home()
    record('16:10 tablet routes','Campaign and Back; updates dialog, no downloads')

def restore():
    # Original profile is exact, not reset-to-physical defaults.
    ui.adb('shell','wm','density','320');ui.adb('shell','wm','size','1080x2400')
    ui.adb('shell','wm','user-rotation','free','0')
    home();validate('home-wide-restored',320)
    record('Restored profile',{'size':ui.adb('shell','wm','size').decode().strip(),
        'density':ui.adb('shell','wm','density').decode().strip()})

def finish():
    home();text=ui.adb('logcat','-d','-b','crash','-v','epoch','-t','100').decode(errors='replace')
    (OUT/'crash-buffer.txt').write_text(text)
    s=json.loads(BUDGET.read_text());recent=[]
    for line in text.splitlines():
        try:
            if float(line.split()[0])>=s['deliveryStarted']:recent.append(line)
        except (ValueError,IndexError):pass
    record('Crash buffer since install',recent)
    pkg=ui.adb('shell','dumpsys','package','com.rbabbit.warzonetowers.lab').decode(errors='replace')
    record('Installed build',[x.strip() for x in pkg.splitlines() if 'versionCode=' in x or 'versionName=' in x])
    s['usedSeconds']+=time.time()-s.pop('deliveryStarted')
    s['finishedUtc']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
    assert s['usedSeconds']<=600,s
    BUDGET.write_text(json.dumps(s,indent=2));print(json.dumps(s,indent=2),flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
