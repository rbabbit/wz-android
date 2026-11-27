import check92 as q,time,subprocess,io,json
from PIL import Image
ADB=q.ui.ADB;APP='com.rbabbit.warzonetowers.lab'
def record(name):
 p=subprocess.Popen([ADB,'-s','emulator-5562','shell','screenrecord','--time-limit','12','--bit-rate','2000000','/sdcard/loading92-'+name+'.mp4'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 return p

def finish(p,name):
 p.wait(timeout=15);q.adb('pull','/sdcard/loading92-'+name+'.mp4',str(q.OUT/(name+'.mp4')))
 q.adb('shell','rm','/sdcard/loading92-'+name+'.mp4')

def return_dialog(name):
 q.ui.back();q.ui.wait('Return to',12);q.shot(name+'-return');q.ui.tap('Return');q.ui.wait('Back to previous page',25)

def wait_game():
 end=time.monotonic()+50
 while time.monotonic()<end:
  t=q.ui.tree()
  if any(n.get('content-desc')=='Players' or n.get('text')=='Back' for n in t.iter('node')):return
 raise RuntimeError('Gameplay controls did not appear')

def main():
 mode=__import__('sys').argv[1]
 q.home()
 if mode=='maze':
  q.ui.tap('Maze Escort');q.ui.wait('THE RECOVERED KEY');q.ui.tap('CONTINUE');q.ui.wait('Begin Escort');p=record(mode);q.ui.tap('Begin Escort');q.ui.wait('Start escort',45);q.shot('maze-live');finish(p,mode)
  q.ui.tap('Back');q.ui.wait('Return to Maze Escort',12);q.shot('maze-return');q.ui.tap('Cancel');q.ui.wait('Start escort',12);q.ui.tap('Build');q.shot('maze-cancel-input');q.ui.tap('Back');q.ui.wait('Return to Maze Escort',12);q.ui.tap('Return');q.ui.wait('THE RECOVERED KEY',25);q.shot('maze-returned')
 elif mode in ('towers','survival','quick','ffa','challenge'):
  q.ui.tap({'towers':'Towers','survival':'Towers','quick':'Quick Game','ffa':'FFA','challenge':'FFA'}[mode]);q.ui.wait({'towers':'PLAY SURVIVAL','survival':'PLAY SURVIVAL','quick':'levels completed','ffa':'START FFA','challenge':'START FFA'}[mode])
  if mode=='survival':q.ui.tap('Play Survival',True);q.ui.wait('60 waves')
  if mode=='challenge':q.ui.tap('Open single-player Challenge',True);q.ui.wait('PLAY CHALLENGE')
  label={'towers':'Start game, Waves','survival':'PLAY SURVIVAL','quick':'PLAY LEVEL 1','ffa':'START FFA','challenge':'PLAY CHALLENGE'}[mode]
  if mode=='towers':
   print(q.ui.labels(),flush=True)
   label='PLAY'
  p=record(mode);q.ui.tap(label);wait_game();q.shot(mode+'-live');finish(p,mode);return_dialog(mode);q.shot(mode+'-returned')
 print('PASS',mode,flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  print(q.ui.labels(),flush=True);q.shot('failure-'+__import__('sys').argv[1]);raise
