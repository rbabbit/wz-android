from pathlib import Path
import sys,time,json,base64
sys.path.insert(0,str(Path.cwd()/'qa/war-table-09985'));import ui
Q=Path(__file__).resolve().parent;ui.OUT=Q
DEADLINE=1795790733
# Each evaluation is an external observer attached to the exact installed APK.
def evaluate(code):
 token='q109_'+str(time.time_ns());wrapped='(()=>{const host=window.parent?.WarzoneHost?window.parent:window;return (function(window,document){return eval('+json.dumps(code)+');}).call(host,host,host.document);})()'
 ui.adb('shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p','com.rbabbit.warzonetowers.lab','--es','id',token,'--es','code',base64.b64encode(wrapped.encode()).decode())
 path='/sdcard/Android/data/com.rbabbit.warzonetowers.lab/files/cw-qa-'+token+'.json';end=time.time()+8
 while time.time()<end:
  try:
   result=json.loads(ui.adb('shell','cat',path).decode());ui.adb('shell','rm',path)
   if isinstance(result,str):
    try:return json.loads(result)
    except ValueError:pass
   return result
  except Exception:time.sleep(.1)
 raise RuntimeError('Observer unavailable')
if __name__=='__main__':
 print(evaluate("(()=>{let g=document.getElementById('warzone-game-frame')?.contentWindow||window;return JSON.stringify({ready:g.QuickTowers?.report(),music:g.BlockNightAndroid?.musicState?.(),wheel:window.WarzoneCommandWheel?.report(),error:window.errorLog?.slice(-3)});})()"))
