import sys,time,json,traceback,re,io,os,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'qa/war-table-09985'));import ui
ui.OUT=OUT;raw_adb=ui.adb;START=time.monotonic();budgetPath=OUT/'test-budget.json'
if not budgetPath.exists():budgetPath.write_text(json.dumps({'limitSeconds':3600,'stages':[]},indent=2))
budget=json.loads(budgetPath.read_text());used=sum(s['seconds'] for s in budget['stages']);counter=0;RESERVE=60

def adb(*args,**kw):
 if used+time.monotonic()-START>budget['limitSeconds']-RESERVE:raise RuntimeError('One-hour test reserve reached')
 kw.setdefault('timeout',12);return raw_adb(*args,**kw)
ui.adb=adb

def tree():
 global counter
 counter+=1;name='/sdcard/responsive90-%d-%d.xml'%(os.getpid(),counter);adb('shell','uiautomator','dump',name)
 try:return ET.fromstring(adb('shell','cat',name))
 except Exception as e:raise ET.ParseError('No fresh hierarchy') from e
ui.tree=tree

def home():ui.wait('Home, Warzone 2100 version',seconds=20)
def profile(size,density,width,height):
 adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');adb('shell','wm','user-rotation','lock','1');adb('shell','wm','size',size);adb('shell','wm','density',str(density));adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity')
 end=time.monotonic()+35
 while time.monotonic()<end:
  try:
   im=Image.open(io.BytesIO(adb('exec-out','screencap','-p')));t=tree()
   if any('System UI' in n.get('text','') and 'responding' in n.get('text','') for n in t.iter('node')):raise RuntimeError('System UI ANR in display fixture')
   if im.size==(width,height) and any(n.get('content-desc','').startswith('Home, Warzone') and n.get('bounds')=='[0,0][%d,%d]'%(width,height) for n in t.iter('node')):print('Actual viewport',width,height,'density',density,flush=True);return
  except RuntimeError:raise
  except Exception:pass
 raise RuntimeError('Viewport did not stabilise')
def back_home():
 for _ in range(5):
  t=tree();scenes=[n for n in t.iter('node') if n.get('class')=='android.view.ViewGroup' and n.get('content-desc') in {'CAMPAIGN','QUICK GAME','MAZE ESCORT','SELECT MISSION','TOWERS','SURVIVAL','REWARDS','SAVED GAMES','FFA SAVES','FFA','CHALLENGE','SELECT GAME MAP','MULTIPLAYER','FIELD GUIDE','GAME HUB','ABOUT & LICENCES','PLAY GAMES'}]
  if not scenes and any('Home, Warzone' in b for a,b,c in ui.labels(t)):return
  ui.back()
 raise RuntimeError('Home not restored')
def shot(name):
 t=tree();png=adb('exec-out','screencap','-p');Image.open(io.BytesIO(png)).verify();(OUT/(name+'.xml')).write_bytes(ET.tostring(t));(OUT/(name+'.png')).write_bytes(png);im=Image.open(io.BytesIO(png)).convert('RGB');im.thumbnail((1400,900));im.save(OUT/(name+'.jpg'));print(name,flush=True)
def main():
 action=sys.argv[1]
 if action=='profile':profile(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]));shot(sys.argv[6]);return
 if action=='page':
  back_home();label=sys.argv[2];ui.tap(label);ui.wait(sys.argv[3]);shot(sys.argv[4]);return
 if action=='nested':ui.tap(sys.argv[2],True);ui.wait(sys.argv[3]);shot(sys.argv[4]);return
 if action=='home':back_home();shot(sys.argv[2]);return
 raise RuntimeError(action)
if __name__=='__main__':
 try:main()
 except Exception:
  traceback.print_exc()
  try:shot('audit-failure')
  except Exception:pass
  raise
 finally:
  elapsed=time.monotonic()-START;budget['stages'].append({'name':' '.join(sys.argv[1:]),'seconds':elapsed});budget['usedSeconds']=used+elapsed;budgetPath.write_text(json.dumps(budget,indent=2))
