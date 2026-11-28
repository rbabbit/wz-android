from pathlib import Path
import sys,json,time
R=Path.cwd();Q=R/'work/mp-polish-124';sys.path.insert(0,str(R/'work/mp-room-122'));import live122 as l
l.ui.OUT=Q
s=l.join();(Q/'joined-native.json').write_text(json.dumps(s,indent=2));print(json.dumps({'phase':s['phase'],'permissions':s['native']['permissions'],'players':s['native']['players']})[:1800]);l.shot('room-first')
g=l.ev("JSON.stringify({viewport:[innerWidth,innerHeight],tools:[...document.querySelector('.mp-room-controls').children].filter(e=>!e.hidden).map(e=>({id:e.id,rect:e.getBoundingClientRect().toJSON()})),chat:document.querySelector('.mp-room-chat').getBoundingClientRect().toJSON(),rail:document.querySelector('.mp-room-controls').getBoundingClientRect().toJSON()})");(Q/'room-geometry.json').write_text(json.dumps(g,indent=2));print(json.dumps(g)[:1400])
