import check93 as q,time,sys,io,json
from PIL import Image
mode=sys.argv[1];size,density,expected=('720x1280','320',(1280,720)) if mode=='compact' else ('1536x2048','240',(2048,1536))
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');q.adb('shell','wm','user-rotation','lock','1');q.adb('shell','wm','size',size);q.adb('shell','wm','density',density)
q.home();actual=Image.open(io.BytesIO(q.adb('exec-out','screencap','-p'))).size;assert actual==expected,actual
q.ui.tap('Maze Escort');q.ui.wait('THE RECOVERED KEY');q.ui.tap('CONTINUE');q.ui.wait('Begin Escort',75);q.shot(mode+'-briefing')
t=q.ui.tree();labels=q.ui.labels(t);assert any('If every tank is destroyed. The mission fails.' in a for a,b,c in labels)
buttons=[n for n in t.iter('node') if n.get('text')=='Begin Escort'];assert buttons and buttons[0].get('enabled')=='true'
pid=q.adb('shell','pidof','com.rbabbit.warzonetowers.lab').decode().strip().split()[0];value=q.adb('logcat','-d','--pid='+pid,'-s','MazeNarration:I','*:S').decode();assert 'start 1/briefing' in value
(q.OUT/(mode+'-audio.log')).write_text(value);q.ui.tap('Begin Escort');q.ui.wait('Convoy',12);q.ui.tap('Back');q.ui.wait('Return to Maze Escort',12);q.ui.tap('Return');q.ui.wait('THE RECOVERED KEY',25)
(q.OUT/(mode+'.json')).write_text(json.dumps({'actualViewport':actual,'density':int(density),'briefingTextAndBeginVisible':True,'narrationStarted':True,'beginAndReturnWork':True},indent=2));print('PASS',mode,flush=True)
