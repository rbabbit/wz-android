from pathlib import Path
import sys,json,time,datetime
R=Path.cwd();Q=R/'work/mp-polish-124';sys.path.insert(0,str(R/'work/mp-room-122'));import live122 as l

def check(n,c,d=None):
 row={'name':n,'passed':bool(c),'detail':d,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};(Q/'checks.jsonl').open('a').write(json.dumps(row)+'\n');print(('PASS ' if c else 'FAIL ')+n,flush=True);assert c,row

def save(n,x):(Q/(n+'.json')).write_text(json.dumps(x,indent=2))
def shot(n):l.ui.OUT=Q;l.shot(n)
def wait(f,sec=15):return l.wait(f,sec)
def geometry():return l.ev("JSON.stringify({size:[innerWidth,innerHeight],leave:document.getElementById('room-leave').getBoundingClientRect().toJSON(),ready:document.getElementById('mp-room-ready').getBoundingClientRect().toJSON(),input:document.getElementById('mp-room-chat-input').getBoundingClientRect().toJSON(),send:document.getElementById('mp-room-chat-send').getBoundingClientRect().toJSON(),railScroll:document.querySelector('.mp-room-controls').scrollTop})")
s=l.state();check('real-private-native-room',s['phase']=='room' and s['native']['ready'])
g=geometry();check('ready-leave-visible-no-scroll',g['leave']['bottom']<=g['size'][1] and g['ready']['top']>0 and g['railScroll']==0,g)
l.tap('mp-room-team');l.ui.tap('TB');s=wait(lambda s:s['native']['players'][0]['team']==1 and s['report']['pending'] is None);save('team-confirmed',s);check('native-team-change-confirmed',True)
target=next(x for x in s['native']['permissions']['allowedPositions'] if x!=s['native']['localPosition']);l.tap('mp-room-position');l.ui.tap('S'+str(target+1));s=wait(lambda s:s['native']['localPosition']==target and s['report']['pending'] is None);save('slot-confirmed',s);check('native-slot-change-confirmed',True)
l.tap('mp-room-ready');wait(lambda s:s['native']['local']['ready'] and s['report']['pending'] is None);l.tap('mp-room-ready');wait(lambda s:not s['native']['local']['ready'] and s['report']['pending'] is None);check('ready-and-unready-native',True)
l.tap('mp-room-chat-toggle');l.ui.adb('shell','input','text','MP124-typed-chat');g=geometry();save('keyboard-geometry',g);shot('chat-keyboard');check('composer-and-send-visible-with-keyboard',0<=g['input']['top']<g['input']['bottom']<=g['size'][1] and 0<=g['send']['top']<g['send']['bottom']<=g['size'][1],g)
l.tap('mp-room-chat-send');s=wait(lambda s:any(m.get('text')=='MP124-typed-chat' for m in s['native']['messages']));check('typed-chat-native-echo',l.ev("document.getElementById('mp-room-chat-input').value")=='' );save('typed-chat',s)
l.ui.adb('shell','input','text','Retain124');l.ui.adb('shell','input','keyevent','4');check('back-retains-draft-and-room',l.state()['phase']=='room' and l.ev("document.getElementById('mp-room-chat-input').value")=='Retain124')
if l.state()['report']['composerOpen']:l.tap('mp-room-chat-toggle')
l.tap('mp-room-chat-toggle');check('chat-reopen-retains-draft',l.ev("document.getElementById('mp-room-chat-input').value")=='Retain124');l.ui.adb('shell','input','keyevent','66');wait(lambda s:any(m.get('text')=='Retain124' for m in s['native']['messages']));check('IME-send-native-echo',True)
l.ui.adb('shell','input','keyevent','4');l.tap('mp-room-chat-toggle')
l.tap('mp-room-quick-toggle');shot('quick-chat');l.ui.tap('Please wait');s=wait(lambda s:any('Please wait' in m.get('text','') for m in s['native']['messages']));save('quickchat-confirmed',s);check('native-quickchat-echo',True)
l.tap('mp-room-quick-toggle');l.ui.tap('Notices');check('notices-native-catalog',l.ev("document.querySelectorAll('.mp-room-quick-list button').length")==4);l.ui.tap('Reactions');check('reactions-native-catalog',l.ev("document.querySelectorAll('.mp-room-quick-list button').length")==10);l.tap('mp-room-quick-close')
l.tap('mp-room-roster-toggle');check('roster-collapsed',l.ev("document.getElementById('mp-room-players').hidden"));l.tap('mp-room-roster-toggle');check('roster-expanded',not l.ev("document.getElementById('mp-room-players').hidden"))
l.tap('mp-room-map-toggle');shot('map-preview');check('native-map-pixels-visible',l.ev("!document.getElementById('mp-room-map-canvas').hidden"));l.ui.adb('shell','input','keyevent','4');wait(lambda s:not s['report']['mapOpen']);l.tap('mp-room-options-toggle');shot('options');check('host-options-visible',l.ev("document.getElementById('mp-room-options-list').children.length")==6);l.ui.adb('shell','input','keyevent','4');check('back-from-panels-keeps-room',l.state()['phase']=='room');shot('room-core-complete')
