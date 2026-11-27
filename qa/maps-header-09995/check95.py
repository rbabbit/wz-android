import sys,time,json,atexit,io,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'qa/war-table-09985'));import ui
START=time.monotonic();P=OUT/'budget.json';budget=json.loads(P.read_text());used=budget['usedSeconds'];raw=ui.adb
def adb(*args,**kw):
 if used+time.monotonic()-START>570:raise RuntimeError('10-minute testing reserve reached')
 kw.setdefault('timeout',25);return raw(*args,**kw)
ui.adb=adb;ui.OUT=OUT
@atexit.register
def record():
 budget=json.loads(P.read_text())
 budget['stages'].append({'stage':' '.join(sys.argv[1:]) or Path(sys.argv[0]).stem,'seconds':time.monotonic()-START});budget['usedSeconds']=sum(x['seconds'] for x in budget['stages']);P.write_text(json.dumps(budget,indent=2))
def shot(name):
 t=ui.tree();(OUT/(name+'.xml')).write_bytes(ET.tostring(t));data=adb('exec-out','screencap','-p');(OUT/(name+'.png')).write_bytes(data);im=Image.open(io.BytesIO(data));im.thumbnail((1400,1000));im.convert('RGB').save(OUT/(name+'.jpg'));print(name,flush=True)
def home():
 adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity');t=ui.tree()
 if any('System UI' in n.get('text','') and 'responding' in n.get('text','') for n in t.iter('node')):shot('system-ui-fixture');ui.tap('Close app')
 ui.wait('Home, Warzone',25)
