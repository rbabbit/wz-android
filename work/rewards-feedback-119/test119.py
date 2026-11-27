from pathlib import Path
import sys,time,json,hashlib,datetime
R=Path.cwd();Q=R/'work/rewards-feedback-119';sys.path.insert(0,str(Q));import routes119 as routes,qa119 as qa
ui=routes.ui;ui.OUT=Q

def check(name,ok,detail=None):
 with (Q/'checks.jsonl').open('a') as f:f.write(json.dumps(dict(name=name,passed=bool(ok),detail=detail,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))+'\n')
 assert ok,name+': '+str(detail)
 print('PASS',name,flush=True)

def n(action='feedback-state'):return routes.native(action)
def wait(predicate,seconds=10,action='feedback-state'):
 end=time.time()+seconds;last=None
 while time.time()<end:
  last=routes.native(action)
  if predicate(last):return last
  time.sleep(.08)
 raise RuntimeError('State timeout '+str(last))
def tap_native(label):
 data=routes.native();b=next((b for b in reversed(data['controls']) if b['text']==label and b['enabled']),None);assert b,'Missing native '+label
 l,t,r,d=b['bounds'];ui.adb('shell','input','tap',str((l+r)//2),str((t+d)//2))
def button(s):return next(b for b in s['buttons'] if b['description']=='Feedback component fixture')
def point(s):
 l,t,r,b=button(s)['bounds'];return (l+r)//2,(t+b)//2

def component():
 old=ui.adb('shell','settings','get','system','sound_effects_enabled').decode().strip();(Q/'sound-setting-before.json').write_text(json.dumps(dict(stored=old!='null',value=old)))
 try:
  ui.adb('shell','settings','put','system','sound_effects_enabled','1');s=n('feedback-open');s=wait(lambda s:s['soundReady']);check('Sound fixture native audio ready',s['ringer']==2 and s['systemVolume']>0 and not s['muted'],s)
  x,y=point(s);before=s;ui.adb('shell','input','motionevent','DOWN',str(x),str(y));down=n();check('Immediate pressed tint and depression',button(down)['pressed'] and button(down)['foreground'] and button(down)['scaleX']<1 and button(down)['scaleY']<1 and down['fixtureClicks']==0,down);ui.shot('feedback-component-pressed')
  ui.adb('shell','input','motionevent','UP',str(x),str(y));ui.adb('shell','input','tap',str(x),str(y));s=wait(lambda s:s['fixtureClicks']>=1);check('One accepted click dispatch and quiet sound for rapid repeat',s['fixtureClicks']==1 and s['dispatched']==before['dispatched']+1 and s['soundStreams']==before['soundStreams']+1 and s['suppressed']>before['suppressed'],s);check('Acknowledgement painted before callback',s['paintBeforeDispatch']==1,s)
  s=wait(lambda s:not button(s)['pending']);check('Label and pressed state restore',button(s)['text']=='START FFA' and not button(s)['pressed'] and button(s)['scaleX']==1,s)
  before=n('feedback-disabled');ui.adb('shell','input','tap',str(x),str(y));s=n();check('Disabled action silent and blocked',s['accepted']==before['accepted'] and s['soundStreams']==before['soundStreams'] and s['fixtureClicks']==before['fixtureClicks'],s);n('feedback-enabled')
  before=n();ui.adb('shell','input','swipe',str(x),str(y),str(x-200),str(y-160),'180');s=n();check('Cancelled gesture silent and blocked',s['accepted']==before['accepted'] and s['fixtureClicks']==before['fixtureClicks'] and s['soundStreams']==before['soundStreams'],s)
  ui.adb('shell','settings','put','system','sound_effects_enabled','0');before=n();ui.adb('shell','input','tap',str(x),str(y));s=wait(lambda s:s['fixtureClicks']==before['fixtureClicks']+1);check('Muted touch sounds retain activation without audio',s['soundStreams']==before['soundStreams'] and s['mutedSounds']==before['mutedSounds']+1,s);wait(lambda s:not button(s)['pending'])
  before=n('feedback-key');ui.adb('shell','input','keyevent','66');s=wait(lambda s:s['fixtureClicks']==before['fixtureClicks']+1);check('Keyboard activation dispatches once',s['dispatched']==before['dispatched']+1,s);wait(lambda s:not button(s)['pending']);before=n();n('feedback-accessible');s=wait(lambda s:s['fixtureClicks']==before['fixtureClicks']+1);check('Accessibility activation dispatches once',s['dispatched']==before['dispatched']+1,s);wait(lambda s:not button(s)['pending'])
 finally:
  if old=='null':ui.adb('shell','settings','delete','system','sound_effects_enabled')
  else:ui.adb('shell','settings','put','system','sound_effects_enabled',old)
  n('feedback-close')
 check('Sound preference restored',ui.adb('shell','settings','get','system','sound_effects_enabled').decode().strip()==old)

def artwork():
 tap_native('Towers');s=routes.native();tap_native(next(b['text'] for b in s['controls'] if b['text'].startswith('REWARDS ')))
 for category in ['Defences','Artillery','Support','Fortresses']:
  tap_native(category);s=n();check(category+' preview uses high-resolution region',s['previewWidth']>=512 and s['previewHeight']>=512,s);ui.shot('rewards-'+category.lower())
 s=n('feedback-art-all');(Q/'all-art-sizes.json').write_text(json.dumps(s['art'],indent=2));check('All 32 catalogue images load at high resolution',len(s['art'])==32 and all(min(a['width'],a['height'])>=512 for a in s['art']),s['art'])
 tap_native('Defences');ui.adb('shell','wm','size','1280x720');ui.shot('rewards-defences-compact');ui.adb('shell','wm','size','2400x1080');ui.back();routes.wait(lambda s:any(b['text']=='PLAY' for b in s['controls']));check('Rewards return keeps Towers controls',True)

if __name__=='__main__':
 p=Q/'final119.apk';digest=hashlib.file_digest(p.open('rb'),'sha256').hexdigest();where=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[1];check('Exact normal APK installed',ui.adb('shell','sha256sum',where).decode().split()[0]==digest,digest);(Q/'installed-identity.json').write_text(json.dumps(dict(sha256=digest,packagePath=where),indent=2));component();artwork();print('Component and artwork checks complete',flush=True)
