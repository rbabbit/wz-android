from helpers124 import *
def tapwheel(key):
 b=l.ev("(()=>{const e=document.querySelector('#cw-sectors [data-cw=\""+key+"\"] .cw-sector-label')||document.querySelector('#cw-shortcuts [data-cw=\""+key+"\"]');const r=e.getBoundingClientRect();return JSON.stringify({x:r.x+r.width/2,y:r.y+r.height/2,d:devicePixelRatio})})()");v=l.native();l.ui.adb('shell','input','tap',str(round(v['x']+b['x']*b['d']*v['scale'])),str(round(v['y']+b['y']*b['d']*v['scale'])))
tapwheel('build');time.sleep(.8);r=l.ev('JSON.stringify(WarzoneCommandWheel.report())');save('physical-build',r);check('physical-build-opens-native-panel',r.get('lastResult',{}).get('key')=='build' and r['lastResult']['accepted']);shot('mp-build');l.ui.back();time.sleep(.3)
# Exercise the direct Build-close-Build path, which previously masked stale requests.
tapwheel('wheel');tapwheel('build');time.sleep(.8);r=l.ev('JSON.stringify(WarzoneCommandWheel.report())');check('direct-build-close-build-reopen',r['lastResult']['accepted']);l.ui.back()
