from pathlib import Path
import sys,json,time,datetime
R=Path.cwd();Q=R/'work/mp-polish-124';sys.path.insert(0,str(R/'work/mp-room-122'));import live122 as l

def check(n,c,d=None):
 row={'name':n,'passed':bool(c),'detail':d,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};(Q/'checks.jsonl').open('a').write(json.dumps(row)+'\n');print(('PASS ' if c else 'FAIL ')+n,flush=True);assert c,row

def save(n,x):(Q/(n+'.json')).write_text(json.dumps(x,indent=2))
def shot(n):l.ui.OUT=Q;l.shot(n)
def wait(f,sec=15):return l.wait(f,sec)
def geometry():return l.ev("JSON.stringify({size:[innerWidth,innerHeight],leave:document.getElementById('room-leave').getBoundingClientRect().toJSON(),ready:document.getElementById('mp-room-ready').getBoundingClientRect().toJSON(),input:document.getElementById('mp-room-chat-input').getBoundingClientRect().toJSON(),send:document.getElementById('mp-room-chat-send').getBoundingClientRect().toJSON(),railScroll:document.querySelector('.mp-room-controls').scrollTop})")
