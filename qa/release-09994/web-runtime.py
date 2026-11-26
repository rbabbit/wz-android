import check94 as q,json,hashlib,time
apk=q.Path('C:/timerApp/releases/0.99.94/Warzone-2100-Android-0.99.94-Web.apk')
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
q.adb('shell','wm','size','2400x1080');q.adb('shell','wm','density','320');q.adb('shell','wm','user-rotation','lock','1')
print(q.adb('install','-r',str(apk),timeout=150).decode(),flush=True)
path=q.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[-1]
actual=q.adb('shell','sha256sum',path).decode().split()[0]
with apk.open('rb') as f:expected=hashlib.file_digest(f,'sha256').hexdigest()
assert actual==expected
q.home();q.shot('web-home')
for label,wait in [('Campaign','THE PROJECT'),('Towers','PLAY SURVIVAL'),('Quick Game','levels completed'),('Maze Escort','THE RECOVERED KEY'),('FFA','START FFA')]:
 q.ui.tap(label);q.ui.wait(wait,15);q.shot('web-'+label.lower().replace(' ','-'));q.ui.back();q.ui.wait('Home, Warzone',12)
q.ui.tap('Maze Escort');q.ui.wait('THE RECOVERED KEY');q.ui.tap('CONTINUE');q.ui.wait('Begin Escort',75);q.shot('web-maze-briefing')
pid=q.adb('shell','pidof','com.rbabbit.warzonetowers.lab').decode().strip().split()[0]
logs=q.adb('logcat','-d','--pid='+pid,'-s','MazeNarration:I','*:S').decode();assert 'start 1/briefing' in logs
q.ui.tap('Begin Escort');q.ui.wait('Convoy',12);q.ui.back();q.ui.wait('Return to Maze Escort',12);q.ui.tap('Return');q.ui.wait('THE RECOVERED KEY',25);q.shot('web-maze-returned')
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
(q.OUT/'web-runtime.json').write_text(json.dumps({'passed':True,'candidateAPK_SHA256':actual,'versionName':'0.99.94','versionCode':95000194,'normalRelease':True,'menuPages':['campaign','towers','quick-game','maze','ffa'],'mazeNativeGameplay':True,'mazeNarrationStarted':True,'returnRestoredMenu':True,'seeded':False},indent=2));print('PASS exact Web APK runtime',flush=True)
