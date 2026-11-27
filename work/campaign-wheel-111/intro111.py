from qa111 import *
def intro():
 token='intro111_'+str(time.time_ns());ui.adb('shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p','com.rbabbit.warzonetowers.lab','--es','id',token,'--ez','intro','true');path='/sdcard/Android/data/com.rbabbit.warzonetowers.lab/files/cw-qa-'+token+'.json'
 end=min(time.time()+8,DEADLINE)
 while time.time()<end:
  try:
   value=json.loads(ui.adb('shell','cat',path).decode());ui.adb('shell','rm',path);return value
  except Exception:time.sleep(.1)
 raise RuntimeError('Native narration observer unavailable')
def wait_intro(condition,seconds=8):
 end=time.time()+seconds;last=None
 while time.time()<end:
  last=intro()
  if condition(last):return last
  time.sleep(.2)
 raise RuntimeError('Narration state timeout '+str(last))
