from pathlib import Path
import sys,json,time,datetime
sys.path.insert(0,str(Path(__file__).resolve().parent));import live122 as l
Q=l.Q
def check(name,condition,detail=None):
 row={'name':name,'passed':bool(condition),'detail':detail,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 with (Q/'checks.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(('PASS ' if condition else 'FAIL ')+name,flush=True)
 if not condition:raise AssertionError(row)
def wait(test,seconds=12):return l.wait(test,seconds)
def save(name,s):
 (Q/(name+'.json')).write_text(json.dumps(s,indent=2))
def choose(id,label):l.tap(id);l.ui.tap(label)
def geometry():return l.ev("JSON.stringify({size:[innerWidth,innerHeight],room:document.getElementById('mp-room').getBoundingClientRect().toJSON(),chat:document.querySelector('.mp-room-chat').getBoundingClientRect().toJSON(),leave:document.getElementById('room-leave').getBoundingClientRect().toJSON(),rail:document.querySelector('.mp-room-controls').getBoundingClientRect().toJSON(),input:document.getElementById('mp-room-chat-input').getBoundingClientRect().toJSON(),send:document.getElementById('mp-room-chat-send').getBoundingClientRect().toJSON(),sendDisabled:document.getElementById('mp-room-chat-send').disabled,readyDisabled:document.getElementById('mp-room-ready').disabled})")
if __name__=='__main__':
 stage=sys.argv[1] if len(sys.argv)>1 else 'core'
 if stage=='core':
  s=l.state();s=s if s['phase']=='room' else l.join();save('final-room-entry',s);l.shot('final-room-entry');g=geometry();save('final-entry-geometry',g)
  check('native-room-ready',s['native']['ready'] and s['report']['visible']);check('chat-majority-and-leave-in-rail',g['chat']['width']/g['size'][0]>.69 and g['leave']['left']>=g['rail']['left'] and g['leave']['bottom']<=g['rail']['bottom'],g)
  check('idle-composer-hidden-send-disabled-full-ready-green',not s['report']['composerOpen'] and g['sendDisabled'] and not g['readyDisabled'] and l.ev("document.getElementById('mp-room-ready').classList.contains('available')"))
  choose('mp-room-team','B');s=wait(lambda s:s['native']['players'][0]['team']==1 and s['report']['pending'] is None);save('final-team-confirmed',s);check('host-confirmed-team-B',True)
  target=(s['native']['localPosition']+1)%4;choose('mp-room-position',str(target+1));s=wait(lambda s:s['native']['localPosition']==target and s['report']['pending'] is None);save('final-slot-confirmed',s);check('host-confirmed-position-move-and-team-swap',True,{'position':target,'team':s['native']['players'][0]['team']})
  l.tap('mp-room-ready');s=wait(lambda s:s['native']['local']['ready'] and s['report']['pending'] is None);check('native-ready-confirmed',True);l.tap('mp-room-ready');wait(lambda s:not s['native']['local']['ready'] and s['report']['pending'] is None);check('native-unready-confirmed',True)
  l.tap('mp-room-chat-toggle');l.ui.adb('shell','input','text','MP122-final-chat');wait(lambda s:s['report']['composerOpen']);g=geometry();save('keyboard-geometry',g);l.shot('final-keyboard-chat');check('top-composer-and-send-visible-with-keyboard',g['input']['top']<90 and 0<=g['send']['top']<g['send']['bottom']<=g['size'][1],g)
  l.tap('mp-room-chat-send');s=wait(lambda s:any(m.get('text')=='MP122-final-chat' for m in s['native']['messages']));save('final-typed-chat',s);check('typed-chat-native-echo-and-draft-cleared',l.ev("document.getElementById('mp-room-chat-input').value")=='' )
  l.ui.adb('shell','input','text','KeepDraft122');l.ui.adb('shell','input','keyevent','4');time.sleep(.3);l.shot('after-keyboard-back');check('keyboard-back-keeps-room-and-draft',l.state()['phase']=='room' and l.ev("document.getElementById('mp-room-chat-input').value")=='KeepDraft122')
  # Close composer without clearing draft; reopen and use keyboard Send.
  if l.state()['report']['composerOpen']:l.tap('mp-room-chat-toggle')
  l.tap('mp-room-chat-toggle');check('draft-retained-on-chat-reopen',l.ev("document.getElementById('mp-room-chat-input').value")=='KeepDraft122');l.ui.adb('shell','input','keyevent','66');s=wait(lambda s:any(m.get('text')=='KeepDraft122' for m in s['native']['messages']));check('IME-Enter-native-send',True)
  l.ui.adb('shell','input','keyevent','4');l.tap('mp-room-chat-toggle')
  l.tap('mp-room-quick-toggle');l.shot('quick-requests');l.ui.tap('Please wait');s=wait(lambda s:any('Please wait' in m.get('text','') for m in s['native']['messages']));save('final-quick-native-chat',s);check('quick-request-native-message',not s['report']['quickOpen'])
  l.tap('mp-room-quick-toggle');l.ui.tap('Notices');l.shot('quick-notices');check('quick-notices-native-catalog',l.ev("document.querySelectorAll('.mp-room-quick-list button').length")==4);l.ui.tap('Reactions');l.shot('quick-reactions');check('quick-reactions-native-catalog-scroll',l.ev("document.querySelectorAll('.mp-room-quick-list button').length")==10);l.tap('mp-room-quick-close')
  l.tap('mp-room-roster-toggle');check('roster-collapses',l.ev("document.getElementById('mp-room-players').hidden"));l.tap('mp-room-roster-toggle');check('roster-expands',not l.ev("document.getElementById('mp-room-players').hidden"))
  l.tap('mp-room-map-toggle');l.shot('final-map-preview');check('actual-map-preview',l.ev("!document.getElementById('mp-room-map-canvas').hidden"));l.ui.adb('shell','input','keyevent','4');wait(lambda s:not s['report']['mapOpen']);check('map-back-keeps-room',l.state()['phase']=='room')
  l.tap('mp-room-options-toggle');l.shot('final-match-options');check('host-options-visible',l.ev("document.getElementById('mp-room-options-list').children.length")==6);l.ui.adb('shell','input','keyevent','4')
  check('background-stable-during-controls',l.state()['report']['art']==s['report']['art']);l.shot('final-room-core-complete');save('core-complete',l.state())
