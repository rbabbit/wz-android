from pathlib import Path
import base64, json, subprocess, time, sys, xml.etree.ElementTree as ET, re
R=Path(__file__).resolve().parents[2]; Q=Path(__file__).resolve().parent
ADB='C:/Users/punke/AppData/Local/Android/Sdk/platform-tools/adb.exe'; PKG='com.rbabbit.warzonetowers.lab'
def adb(*args,timeout=30):
    return subprocess.check_output([ADB,'-s','emulator-5562',*args],timeout=timeout)
def ev(code,host=False):
    token='vt141_'+str(time.time_ns())
    wrapped='(()=>{const g=document.getElementById("warzone-game-frame")?.contentWindow||window;const h=g.parent?.WarzoneHost?g.parent:g;const w='+('h' if host else 'g')+';return(function(window,document){return eval('+json.dumps(code)+');}).call(w,w,w.document);})()'
    adb('shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p',PKG,'--es','id',token,'--es','code',base64.b64encode(wrapped.encode()).decode())
    target='/sdcard/Android/data/'+PKG+'/files/cw-qa-'+token+'.json'; end=time.monotonic()+45
    while time.monotonic()<end:
        raw=subprocess.run([ADB,'-s','emulator-5562','shell','cat',target],capture_output=True).stdout
        if raw:
            value=json.loads(raw);adb('shell','rm',target)
            if isinstance(value,str):
                try:return json.loads(value)
                except ValueError:pass
            return value
        time.sleep(.1)
    raise RuntimeError('External observer unavailable')
def state():
    return ev('JSON.stringify({url:location.href,version:window.WarzoneVtolControls?.report(),touch:window.__kalaWarzoneTouch?.report(),snapshot:window.__warzoneCommands?.report().snapshot,native:window.__warzoneCampaign?.report?.().nativeState||window.PcMultiplayerNative?.state,terrain:window.WarzoneTerrain?.report?.(),error:window.__blockNightLastWindowError})')
def save(name,value=None):
    if value is not None:(Q/(name+'.json')).write_text(json.dumps(value,indent=2),encoding='utf-8')
    (Q/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
def tree():
    adb('shell','uiautomator','dump','/sdcard/vtol141-ui.xml')
    return ET.fromstring(adb('shell','cat','/sdcard/vtol141-ui.xml'))
def labels():return [(n.get('text'),n.get('content-desc'),n.get('bounds')) for n in tree().iter('node') if n.get('text') or n.get('content-desc')]
def tap_label(label):
    nodes=[n for n in tree().iter('node') if n.get('clickable')=='true' and n.get('enabled')=='true' and any(label.lower()==n.get(k,'').lower() for k in ('text','content-desc'))]
    if not nodes:raise RuntimeError('Missing visible control '+label)
    bounds=list(map(int,re.findall(r'\d+',nodes[-1].get('bounds'))));tap((bounds[0]+bounds[2])/2,(bounds[1]+bounds[3])/2)
def tap(x,y):adb('shell','input','tap',str(round(x)),str(round(y)))
def route(action):
    token='vt141route_'+str(time.time_ns())
    adb('shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p',PKG,'--es','id',token,'--es','route',action)
    path='/sdcard/Android/data/'+PKG+'/files/cw-qa-'+token+'.json';end=time.monotonic()+8
    while time.monotonic()<end:
        raw=subprocess.run([ADB,'-s','emulator-5562','shell','cat',path],capture_output=True).stdout
        if raw:
            value=json.loads(raw);adb('shell','rm',path);return value
        time.sleep(.1)
    raise RuntimeError('Native observer route unavailable')
def button(id,host=True):
    view=route('mp-state')
    point=ev('JSON.stringify((()=>{const r=document.getElementById('+json.dumps(id)+').getBoundingClientRect();return{x:r.left+r.width/2,y:r.top+r.height/2,w:window.innerWidth,h:window.innerHeight,dpr:window.devicePixelRatio,mp:!!window.PcMultiplayerSession}})())',host)
    if point['mp']:
        tap(view['x']+point['x']*point['dpr']*view['scale'],view['y']+point['y']*point['dpr']*view['scale'])
    else:tap(point['x']/point['w']*2400,point['y']/point['h']*1080)
def command(action,data=None,timeout=12):
    token='cmdresult'+str(time.time_ns())
    ev('window.'+token+'=null;window.__warzoneCommands.send('+json.dumps(action)+','+json.dumps(data or {})+').then(r=>window.'+token+'=r);true')
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        result=ev('JSON.stringify(window.'+token+')')
        if result:return result
        time.sleep(.1)
    raise RuntimeError('Native command not acknowledged '+action)
def canvas_tap(x,y):
    point=ev('JSON.stringify({dpr:devicePixelRatio,w:innerWidth,h:innerHeight,frame:(window.parent?.document.getElementById("warzone-game-frame")?.getBoundingClientRect()?.toJSON())||null,mp:!!window.PcMultiplayerControls})')
    if point['mp']:
        view=route('mp-state');offset=point['frame'] or {'left':0,'top':0}
        tap(view['x']+(x+offset['left'])*point['dpr']*view['scale'],view['y']+(y+offset['top'])*point['dpr']*view['scale'])
    else:
        offset=point['frame'] or {'left':0,'top':0};tap((x+offset['left'])*point['dpr'],(y+offset['top'])*point['dpr'])
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='labels':print(json.dumps(labels())[:6000])
    else:
        value=state();save(sys.argv[1] if len(sys.argv)>1 else 'current',value);print(json.dumps(value)[:4000])
