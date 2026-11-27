from qa111 import *
def worldtap(wx,wy,z=0,offset=-4):
 code="(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,p=g.WarzoneTerrain.project("+str(wx)+","+str(wy)+","+str(z)+"),f=document.getElementById('warzone-game-frame').getBoundingClientRect();if(!p)return null;return JSON.stringify({x:f.x+p.x*f.width/g.innerWidth,y:f.y+(p.y+"+str(offset)+")*f.height/g.innerHeight,w:window.innerWidth,h:window.innerHeight,pick:g.WarzoneTerrain.pick(p.x,p.y)});})()"
 b=e(code);assert b,b
 w,h=map(int,re.findall(r'(\d+)x(\d+)',ui.adb('shell','wm','size').decode())[-1]);ui.adb('shell','input','tap',str(round(b['x']*w/b['w'])),str(round(b['y']*h/b['h'])));return b
# Normal starting constructor, not a seeded unit. Use native map position for the footprint.
before=e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify(g.__warzoneCommands.report().snapshot.trucks.find(t=>t.id===160005));})()")
print('PICK',worldtap((before['x']+.5)*128,(before['y']+.5)*128,2),flush=True)
end=time.time()+8
while time.time()<end:
 selected=e("JSON.stringify(document.getElementById('warzone-game-frame').contentWindow.__warzoneCommands.report().snapshot.selectedUnits)")
 if any(t['id']==160005 for t in selected):break
 time.sleep(.2)
check('Normal truck selection after menu returns',any(t['id']==160005 for t in selected),selected)
# This nearby tile is visible, level ground; pick validates actual world intersection.
p=worldtap((before['x']+3.5)*128,(before['y']+.5)*128,2,0);check('Move target projects to intended reachable tile',p['pick']['x']==before['x']+3 and p['pick']['y']==before['y'],p)
end=time.time()+16;seenOrder=False;after=None
while time.time()<end:
 after=e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify(g.__warzoneCommands.report().snapshot.trucks.find(t=>t.id===160005));})()")
 seenOrder|=after['order']!=0
 if after['x']!=before['x'] or after['y']!=before['y']:break
 time.sleep(.25)
check('Native move order and position change',seenOrder and (after['x']!=before['x'] or after['y']!=before['y']),{'before':before,'after':after});shot('delivery-native-movement')
(Q/'native-movement.json').write_text(json.dumps({'before':before,'after':after,'target':p},indent=2))
mainwheel();tap('#cw-sectors [data-cw=units]');tap('#cw-units [data-cw=all]');time.sleep(.5)
mainwheel();tap('#cw-sectors [data-cw=patrol]');armed=e("document.getElementById('warzone-game-frame').contentWindow.__kalaWarzoneTouch.report().autoFight");check('Patrol handler arms targeting for combat units',armed)
mainwheel();tap('#cw-centre');check('Wheel return clears held input',not state()['input'])
