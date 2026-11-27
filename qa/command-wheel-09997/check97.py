from pathlib import Path
import sys,time,json,atexit,io,xml.etree.ElementTree as ET,base64
from PIL import Image
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.OUT=O
P=O/'budget.json'
if not P.exists():P.write_text(json.dumps({'limitSeconds':3600,'startedUtc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'usedSeconds':0,'stages':[]}))
START=time.monotonic();prior=json.loads(P.read_text())['usedSeconds'];raw=ui.adb
@atexit.register
def record():
 b=json.loads(P.read_text());b['stages'].append({'stage':Path(sys.argv[0]).stem,'seconds':time.monotonic()-START});b['usedSeconds']=sum(i['seconds'] for i in b['stages']);P.write_text(json.dumps(b,indent=2))
def adb(*a,**kw):
 if prior+time.monotonic()-START>3500:raise RuntimeError('Testing cap reserve reached; ask before extension')
 return raw(*a,**kw)
ui.adb=adb

def shot(name):
 t=ui.tree();(O/(name+'.xml')).write_bytes(ET.tostring(t));d=adb('exec-out','screencap','-p');(O/(name+'.png')).write_bytes(d);im=Image.open(io.BytesIO(d));im.thumbnail((1400,1000));im.convert('RGB').save(O/(name+'.jpg'));print(name,flush=True)
def evaluate(code,id='read'):
 token=id+'_'+str(time.time_ns());code='(()=>{const host=window.parent?.WarzoneHost?window.parent:window;return (function(window,document){return eval('+json.dumps(code)+');}).call(host,host,host.document);})()';payload=base64.b64encode(code.encode()).decode();adb('shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p','com.rbabbit.warzonetowers.lab','--es','id',token,'--es','code',payload)
 path='/sdcard/Android/data/com.rbabbit.warzonetowers.lab/files/cw-qa-'+token+'.json';end=time.monotonic()+12
 while time.monotonic()<end:
  try:
   x=adb('shell','cat',path).decode();data=json.loads(x)
   if isinstance(data,str):
    try:data=json.loads(data)
    except ValueError:pass
   adb('shell','rm',path);return data
  except Exception:time.sleep(.1)
 raise RuntimeError('External observer result unavailable')
def home():
 adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity');ui.wait('Home, Warzone',25)

def ready(seconds=40,wheel=True):
 end=time.monotonic()+seconds;stable=0
 while time.monotonic()<end:
  labels=[(a,b,c) for a,b,c in ui.labels() if c!="[0,0][0,0]"]
  if (any('Open command wheel'==b for a,b,c in labels) if wheel else any(b=='Research' for a,b,c in labels)) and not any(any(word in a.lower() for word in ['deploying','preparing the match','loading']) for a,b,c in labels):
   stable+=1
   if stable>=3:return
  else:stable=0
 raise RuntimeError('Battle did not finish loading')
def maps(wheel=True):
 ui.tap('FFA');ui.tap('MAPS');ui.wait('Search maps');ui.tap('Search maps by name or author');adb('shell','input','keyevent','123',*(['67']*40));adb('shell','input','text','a_maze');adb('shell','input','keyevent','66');ui.wait('of 1 maps');ui.tap('a_maze, 4 players, downloaded');ui.tap('Play a_maze');ready(wheel=wheel)
