from native116 import *
import hashlib,re

def levelno(cell):return int(re.match(r'Level (\d+)',cell['description']).group(1))
def tap_field(name):
 s=native();v=s[name];assert v['enabled'],name
 l,t,r,b=v['bounds'];assert r>l and b>t
 ui.adb('shell','input','tap',str((l+r)//2),str((t+b)//2))
def browse(delta):
 s=native();old=s['map'];tap_field('next' if delta>0 else 'previous');return wait(lambda n:n['map']!=old)
def correct(s):
 completed=s['completed'];next_level=min(100,completed+1)
 return all(c['enabled']==(levelno(c)<=next_level) and c['locks']==(0 if levelno(c)<=next_level else 1) and ((', locked' in c['description'])==(levelno(c)>next_level)) for c in s['levels'])
def scan(name,direction):
 rows=[]
 for index in range(10):
  s=native();check(name+' map '+s['position']['text'],len(s['levels'])==10 and correct(s),s);rows+=s['levels']
  if index<9:browse(direction)
 check(name+' covers all 100 levels',{levelno(c) for c in rows}==set(range(1,101)))
 (Q/(name+'-100-levels.json')).write_text(json.dumps(rows,indent=2))
def complete_from(previous,level):
 s=native('seed',str(previous));assert s['completed']==previous
 s=native('complete',str(level));check('Completion '+str(level)+' uses saved progress',s['changed'] and s['completed']==level,s)
 return s

with (Q/'final116.apk').open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
path=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[1]
check('Exact installed APK',digest==ui.adb('shell','sha256sum',path).decode().split()[0],digest)
(Q/'installed-identity.json').write_text(json.dumps({'sha256':digest,'packagePath':path},indent=2))
ui.tap('Quick Game');wait(lambda s:s['setup'])
native('seed','0');native('browse','-9');s=native()
check('First level unlocked, next nine locked',correct(s) and sum(c['locks'] for c in s['levels'])==9,s);ui.shot('wide-first-map-locked')
scan('Fresh progression',1);ui.shot('wide-last-map-91-to-100-locked')
s=native();last=next(c for c in s['levels'] if levelno(c)==100);l,t,r,b=last['bounds'];ui.adb('shell','input','tap',str((l+r)//2),str((t+b)//2));s=native()
check('Locked level tap does not enable play',not s['start']['enabled'] and s['start']['text']=='MAP LOCKED',s)
ui.adb('shell','wm','size','1280x720');wait(lambda s:all(c['bounds'][2]<=1280 and c['bounds'][3]<=720 for c in s['levels']));ui.shot('compact-last-map-100-lock')
check('Compact three-digit locked levels remain visible',all(c['visible'] for c in native()['levels']),native())
ui.adb('shell','wm','size','2400x1080');native('browse','-9')
s=complete_from(0,1);check('Completing level 1 removes the next level lock',correct(s) and [c['locks'] for c in s['levels']][:3]==[0,0,1],s);ui.shot('completed-1-unlocked-2')
s=complete_from(9,10);browse(1);s=native();check('Completing map 1 unlocks level 11 without a lock',correct(s) and s['levels'][0]['locks']==0 and s['levels'][1]['locks']==1,s);ui.shot('completed-10-unlocked-11')
ui.back();wait(lambda s:not s['setup']);ui.tap('Quick Game');s=wait(lambda s:s['setup']);check('Unlocked next-map state persists after return',s['completed']==10 and levelno(s['levels'][0])==11 and correct(s),s)
complete_from(89,90);native('browse','9');s=native();check('Completing level 90 unlocks final map level 91',correct(s) and s['levels'][0]['locks']==0 and s['levels'][1]['locks']==1,s)
s=complete_from(98,99);check('Completing level 99 removes level 100 lock',correct(s) and all(c['locks']==0 for c in s['levels']),s);ui.shot('completed-99-unlocked-100')
s=native('complete','100');check('Completed final level has no lock',s['changed'] and s['completed']==100 and correct(s) and all(c['locks']==0 for c in s['levels']),s)
scan('Completed progression',-1)
original=json.loads((Q/'original-fixture-state.json').read_text());native('restore',str(original['completed']) if original['stored'] else 'unset')
ui.back();wait(lambda s:not s['setup']);ui.tap('Quick Game');s=wait(lambda s:s['setup'])
check('Original progression restored with matching lock state',s['completed']==original['completed'] and s['stored']==original['stored'] and correct(s),s)
ui.back();wait(lambda s:not s['setup']);ui.adb('shell','wm','size','2400x1080')
print('All 100 levels, completion boundaries and restored progression checked.',flush=True)
