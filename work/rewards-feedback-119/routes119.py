from pathlib import Path
import sys,time,json,datetime
R=Path.cwd();Q=R/'work/rewards-feedback-119'
sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.OUT=Q
DEADLINE=datetime.datetime.fromisoformat('2026-11-27T22:46:27.570424+00:00').timestamp()
def budget():
 if time.time()>=DEADLINE:raise RuntimeError('Stop at the one-hour ceiling; no extension authorized.')
def native(action='state',value=None):
 budget();token='route117_'+str(time.time_ns());args=['shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p','com.rbabbit.warzonetowers.lab','--es','id',token,'--es','route',action]
 if value is not None:args+=['--es','value',value]
 ui.adb(*args);path='/sdcard/Android/data/com.rbabbit.warzonetowers.lab/files/cw-qa-'+token+'.json';end=min(time.time()+6,DEADLINE)
 while time.time()<end:
  try:
   state=json.loads(ui.adb('shell','cat',path).decode());ui.adb('shell','rm',path)
   if 'probeError' in state:raise RuntimeError(state['probeError'])
   return state
  except (json.JSONDecodeError, __import__('subprocess').CalledProcessError):time.sleep(.1)
 raise RuntimeError('Native observer unavailable')
def wait(test,seconds=15):
 end=min(time.time()+seconds,DEADLINE);last=None
 while time.time()<end:
  last=native()
  if test(last):return last
  time.sleep(.15)
 raise RuntimeError('Timed out: '+json.dumps(last))
def check(name,condition,detail=None):
 with (Q/'checks.jsonl').open('a') as f:f.write(json.dumps({'name':name,'passed':bool(condition),'detail':detail,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
 assert condition,name+': '+str(detail)
 print('PASS '+name,flush=True)
if __name__=='__main__':print(json.dumps(native(sys.argv[1] if len(sys.argv)>1 else 'state',sys.argv[2] if len(sys.argv)>2 else None),indent=2))
