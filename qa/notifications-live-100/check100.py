from pathlib import Path
import sys,time,json,atexit,io,xml.etree.ElementTree as ET,base64
from PIL import Image
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.OUT=O
raw=ui.adb
def adb(*a,**kw):
 import datetime
 if datetime.datetime.now(datetime.timezone.utc)>=datetime.datetime(2026,11,26,20,42,9,tzinfo=datetime.timezone.utc):raise RuntimeError('45 minute approved follow-up test cap reached')
 return raw(*a,**kw)
ui.adb=adb

def shot(name):
 d=adb('exec-out','screencap','-p');(O/(name+'.png')).write_bytes(d);im=Image.open(io.BytesIO(d));im.thumbnail((1400,1000));im.convert('RGB').save(O/(name+'.jpg'));print(name,flush=True)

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

def ready(seconds=45,wheel=True):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  try:
   r=evaluate("(()=>{const g=document.getElementById('warzone-game-frame')?.contentWindow;return JSON.stringify({ready:!!g?.__towersHtml?.isActive?.(),wheel:!!window.WarzoneCommandWheel,clock:g?.__warzoneCommands?.report?.().snapshot?.gameTime});})()")
   if r and r.get('ready') and (r.get('wheel') if wheel else True) and (r.get('clock') or 0)>1000:return
  except Exception:pass
 raise RuntimeError('Native match readiness not observed')

def maps(wheel=True):
 ui.tap('FFA');ui.tap('MAPS');ui.wait('Search maps');ui.tap('Search maps by name or author');adb('shell','input','keyevent','123',*(['67']*40));adb('shell','input','text','a_maze');adb('shell','input','keyevent','66');ui.wait('of 1 maps');ui.tap('a_maze, 4 players, downloaded');ui.tap('Play a_maze');ready(wheel=wheel)
