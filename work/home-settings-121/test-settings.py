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
 return next((n for n in root.iter('node') if label in [n.get('text'),n.get('content-desc')]),None)
def checked(label):
 n=find(label);assert n is not None,label
 return n.get('checked')=='true'
def launch():
 ui.adb('shell','am','start','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity');ui.wait('Settings',12)
def stop():ui.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
launch();ui.shot('delivery-home-wide');root=ui.tree()
check('Home removes only Exit and standalone In-game UI',find('Exit',root) is None and find('In-game UI',root) is None and all(find(n,root) is not None for n in ['Guide','Hub','About','Check for updates','Settings','Campaign','Quick Game','FFA','Towers','Maze Escort','Multiplayer']))
before=ET.parse(Q/'before-home.xml').getroot();names=['Campaign','Quick Game','FFA','Towers','Maze Escort','Single Player','Multiplayer']
check('Actual wide Home mode targets retain their original bounds',all(find(n,before).get('bounds')==find(n,root).get('bounds') for n in names),{n:find(n,root).get('bounds') for n in names})
ui.tap('Settings');ui.wait('Original UI',10);ui.shot('delivery-settings-wide')
original=dict(music=checked('Music'),wheel=checked('Command Wheel'));(Q/'original-preferences.json').write_text(json.dumps(original))
check('Settings contains Music and both In-game UI choices',find('IN-GAME UI') is not None and find('Music') is not None and find('Original UI') is not None and find('Command Wheel') is not None)
check('Settings retains Play Games and Supporter Pack',find('Play Games') is not None and find('Supporter Pack') is not None)
check('Saved Music state retained from baseline',original['music']==(find('Music on',ET.parse(Q/'before-settings.xml').getroot()).get('checked')=='true'))
ui.tap('Music');ui.tap('Original UI');ui.back();ui.wait('Settings',6);stop();launch();ui.tap('Settings');ui.wait('Original UI',6)
check('Music toggle and Original UI persist across app restart',checked('Music')!=original['music'] and checked('Original UI'))
ui.tap('Music');ui.tap('Command Wheel');ui.tap('Back');ui.wait('Settings',6);stop();launch();ui.tap('Settings');ui.wait('Command Wheel',6)
check('Command Wheel persists and Music original state restored',checked('Command Wheel') and checked('Music')==original['music'])
if not original['wheel']:ui.tap('Original UI')
ui.back();ui.wait('Settings',6);ui.tap('Settings');ui.wait('Original UI',6)
check('Repeated Android Back and reopen retain explicit preferences',checked('Music')==original['music'] and checked('Command Wheel')==original['wheel'])
ui.tap('Back');ui.wait('Settings',6)
ui.adb('shell','wm','size','1280x720');ui.shot('delivery-home-phone');root=ui.tree();buttons=[find(n,root) for n in ['Guide','Hub','About','Check for updates','Settings']]
check('Phone footer actions visible and within screen',all(n is not None and int(re.findall(r'\d+',n.get('bounds'))[2])<=1280 for n in buttons))
ui.tap('Settings');ui.wait('Original UI',6);ui.shot('delivery-settings-phone');check('Phone Settings choices and Back visible',all(find(n) is not None for n in ['Music','Original UI','Command Wheel','Back']))
ui.back();ui.adb('shell','wm','size','2400x1080');ui.wait('Settings',6)
print('SETTINGS PASS COMPLETE',flush=True)
