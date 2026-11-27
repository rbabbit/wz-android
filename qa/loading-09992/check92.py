import sys,time,json,subprocess,atexit,xml.etree.ElementTree as ET,io,re
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'qa/war-table-09985'));import ui
raw=ui.adb;START=time.monotonic();P=OUT/'budget.json';budget=json.loads(P.read_text()) if P.exists() else {'limitSeconds':900,'stages':[{'stage':'pre-change audit and reproduction','seconds':json.loads((OUT/'audit-time.json').read_text())['seconds']},{'stage':'visual review allowance','seconds':60}]};used=sum(i['seconds'] for i in budget['stages'])
def adb(*args,**kw):
 if used+time.monotonic()-START>880:raise RuntimeError('Testing cap reserve reached')
 kw.setdefault('timeout',20);return raw(*args,**kw)
ui.adb=adb;ui.OUT=OUT
@atexit.register
def record():
 budget['stages'].append({'stage':' '.join(sys.argv[1:]) or Path(sys.argv[0]).stem,'seconds':time.monotonic()-START});budget['usedSeconds']=sum(i['seconds'] for i in budget['stages']);P.write_text(json.dumps(budget,indent=2))
def shot(name):
 data=adb('exec-out','screencap','-p');(OUT/(name+'.png')).write_bytes(data);im=Image.open(io.BytesIO(data));im.thumbnail((1400,1000));im.convert('RGB').save(OUT/(name+'.jpg'));print(name,flush=True)
def home():
 adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity');ui.wait('Home, Warzone',25)
