import check92 as q,time,sys,io
from PIL import Image
mode=sys.argv[1];size,density,expected=('720x1280','320',(1280,720)) if mode=='compact' else ('1536x2048','240',(2048,1536))
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');q.adb('shell','wm','user-rotation','lock','1');q.adb('shell','wm','size',size);q.adb('shell','wm','density',density);q.adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity')
t=q.ui.tree()
if any('System UI' in n.get('text','') and 'responding' in n.get('text','') for n in t.iter('node')):q.ui.tap('Close app')
q.ui.wait('Home, Warzone',15);im=Image.open(io.BytesIO(q.adb('exec-out','screencap','-p')));assert im.size==expected,im.size
q.ui.tap('Quick Game');q.ui.wait('levels completed');q.ui.tap('PLAY LEVEL 1')
end=time.monotonic()+12
while time.monotonic()<end:
 t=q.ui.tree()
 if any(n.get('class')=='android.widget.TextView' and n.get('text','').endswith('…') for n in t.iter('node')):break
else:raise RuntimeError('No loading status captured')
q.shot(mode+'-loading');print(q.ui.labels(t),flush=True)
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
