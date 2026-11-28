from pathlib import Path
import sys,json,time
Q=Path('work/mp-polish-124');sys.path.insert(0,str(Q));from helpers124 import *
real=l.state()['native'];fixture=json.loads(json.dumps(real));fixture['mapName']='LongMapName_'*20
for p in fixture['players']:p['name']='VeryLongPlayerName'*10
code="(()=>{const actual="+json.dumps(real)+",fixture="+json.dumps(fixture)+";PcMultiplayerRoomUI.accept(fixture);const n=document.querySelector('.mp-room-player-name'),m=document.getElementById('mp-room-map'),cap=document.getElementById('mp-room-capacity'),line=document.querySelector('.mp-room-topline');const r={name:n.scrollWidth>n.clientWidth,map:m.scrollWidth>m.clientWidth,capacity:cap.getBoundingClientRect().right<=line.getBoundingClientRect().right};PcMultiplayerRoomUI.accept(actual);return JSON.stringify(r)})()"
r=l.ev(code);check('UI-only-long-name-ellipsis-map-capacity-preserved',all(r.values()),r)
l.ui.adb('shell','wm','density','480');wait(lambda s:s['viewport'][0]==800,20);g=geometry();save('compact-geometry',g);shot('compact-room');check('compact-ready-leave-visible-without-scroll',g['leave']['bottom']<=g['size'][1] and g['railScroll']==0,g);check('compact-no-horizontal-overflow',l.ev('document.documentElement.scrollWidth<=innerWidth'))
l.tap('mp-room-quick-toggle');l.ui.tap('Reactions');shot('compact-quickchat');r=l.ev("JSON.stringify(document.getElementById('mp-room-quick').getBoundingClientRect().toJSON())");before=l.ev("document.getElementById('mp-room-quick').scrollTop");v=l.native();dpr=l.ev('devicePixelRatio');x=round(v['x']+(r['left']+r['width']/2)*dpr*v['scale']);y1=round(v['y']+(r['bottom']-15)*dpr*v['scale']);y2=round(v['y']+(r['top']+60)*dpr*v['scale']);l.ui.adb('shell','input','swipe',str(x),str(y1),str(x),str(y2),'400');after=l.ev("document.getElementById('mp-room-quick').scrollTop");check('direct-touch-quickchat-scroll',after>before,{'before':before,'after':after});l.ui.back();wait(lambda s:not s['report']['quickOpen']);l.ui.adb('shell','wm','density','320');wait(lambda s:s['viewport'][0]==1200)
# The two leave paths use the actual Android confirmation dialog.
for i in range(2):
 old=l.state()['report']['art'];l.tap('room-leave');l.ui.tap('Stay');check('leave-stay-retains-room-'+str(i),l.state()['phase']=='room');l.tap('room-leave');l.ui.tap('Return');wait(lambda s:s['phase']=='lobby');s=l.join();check('native-room-reentry-'+str(i),s['native']['ready']);check('new-art-no-immediate-repeat-'+str(i),s['report']['art']!=old,{'before':old,'after':s['report']['art']})
shot('reentered-room');save('reentries',l.state())
