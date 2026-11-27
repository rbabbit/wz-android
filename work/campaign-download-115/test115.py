from native115 import *
import hashlib

def shot(name):budget();ui.shot(name)
def choice(label):
 return next((n for n in ui.tree().iter('node') if n.get('text')==label),None)
def banner(s,working=False):
 return s['status']['visible'] and 'Please Download Video first to Play' in s['status']['text'] and s['download']['visible'] and (not working or (s['progress']['visible'] and not s['progress']['indeterminate'] and s['progress']['progress']>0 and '%' in s['status']['text'] and ' MB)' in s['status']['text']))

with (Q/'final115.apk').open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
path=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[1]
check('Exact installed APK',digest==ui.adb('shell','sha256sum',path).decode().split()[0],digest)
(Q/'installed-identity.json').write_text(json.dumps({'sha256':digest,'packagePath':path},indent=2))
s=native('style','unset');check('Unconfigured preference defaults to Command Wheel',s['style'] is None and s['wheel'],s)
ui.tap('In-game UI');node=choice('Command Wheel');check('Default Command Wheel selected in real dialog',node is not None and node.get('checked')=='true');shot('default-command-wheel')
ui.tap('Original UI');s=wait(lambda s:not s['wheel']);check('Explicit Original UI choice retained',not s['wheel']);ui.tap('BACK')
ui.tap('In-game UI');node=choice('Original UI');check('Original choice persists on reopen',node is not None and node.get('checked')=='true')
ui.tap('Command Wheel');s=wait(lambda s:s['wheel']);check('Command Wheel remains selectable',s['wheel']);ui.tap('BACK')
ui.tap('Campaign');s=wait(lambda s:s['setup'] and s['media']['phase']=='idle')
check('Missing videos show header instruction and disabled play',banner(s) and not s['start']['enabled'] and not s['saves']['enabled'],s);shot('missing-videos-wide')
net=ui.adb('emu','network','status').decode();(Q/'network-before.txt').write_text(net)
ui.adb('emu','network','speed','16000')
ui.tap('DOWNLOAD VIDEOS · 205 MB')
s=wait(lambda s:s['media']['phase']=='downloading' and s['media']['downloadedBytes']>1048576,45)
check('Real download shows visible percentage bytes and progress bar',banner(s,True),s);shot('downloading-wide')
ui.tap('CANCEL DOWNLOAD');s=wait(lambda s:not s['media']['downloading'])
check('Pause keeps download instruction and retry visible',banner(s) and not s['start']['enabled'] and 'paused' in s['status']['text'].lower(),s)
prefix=s['media']['downloadedBytes'];check('Pause retains downloaded prefix',prefix>0,prefix)
ui.adb('shell','wm','size','1280x720');shot('paused-compact')
ui.tap('DOWNLOAD VIDEOS · 205 MB')
s=wait(lambda s:s['media']['phase']=='downloading' and s['media']['downloadedBytes']>prefix,45)
check('Compact resumed download progress is visible',banner(s,True),s);shot('downloading-compact')
samples=[];end=min(time.time()+240,DEADLINE)
while time.time()<end:
 s=native();samples.append(s)
 if s['media']['ready'] and not s['media']['downloading']:break
 if s['media']['phase']=='idle' and not s['media']['downloading']:raise RuntimeError('Download failed '+json.dumps(s))
 time.sleep(.3)
else:raise RuntimeError('Bounded real download did not complete')
(Q/'actual-download-samples.json').write_text(json.dumps(samples,indent=2))
check('Verified installation removes download instruction and control',s['media']['phase']=='ready' and not s['download']['visible'] and not s['status']['visible'] and not s['progress']['visible'] and s['start']['enabled'] and s['saves']['enabled'],s);shot('ready-compact')
ui.back();wait(lambda s:not s['setup']);ui.adb('shell','wm','size','2400x1080');ui.tap('Campaign');s=wait(lambda s:s['setup'] and s['media']['ready'])
check('Ready state remains clean after returning to Campaign',not s['status']['visible'] and not s['download']['visible'] and s['start']['enabled'],s);shot('ready-wide-return')
ui.back();wait(lambda s:not s['setup']);native('restore')
original=json.loads((Q/'original-fixture-state.json').read_text());native('style',original['style'] or 'unset');ui.adb('emu','network','speed','full')
ui.tap('Campaign');s=wait(lambda s:s['setup'] and s['media']['ready'])
check('Original prepared media restored and verified',not s['download']['visible'] and not s['status']['visible'],s)
ui.back();wait(lambda s:not s['setup'])
print('Focused download and default-preference checks complete.',flush=True)
