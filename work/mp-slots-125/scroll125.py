from helpers125 import *
# Ten-slot overflow is a temporary UI-only snapshot; no additional native slots or orders are seeded.
real=l.state()['native'];fixture=json.loads(json.dumps(real));fixture['maxPlayers']=10;fixture['permissions']['allowedPositions']=list(range(10));fixture['permissions']['canPosition']=True
l.ev("(()=>{const api=PcMultiplayerRoomUI;window.qa125Accept=api.accept;window.qa125Latest="+json.dumps(real)+";api.accept=value=>{qa125Latest=value;return true};qa125Accept("+json.dumps(fixture)+");return true})()")
try:
 l.ui.adb('shell','wm','density','480');wait(lambda s:s['viewport'][0]==800);l.tap('mp-room-position');shot('ten-slots-scroll-fixture');r=l.ev("JSON.stringify({rect:document.getElementById('mp-room-slot-list').getBoundingClientRect().toJSON(),scroll:document.getElementById('mp-room-slot-list').scrollTop,count:document.getElementById('mp-room-slot-list').children.length,dpr:devicePixelRatio})");v=l.native();x=round(v['x']+(r['rect']['x']+r['rect']['width']/2)*r['dpr']*v['scale']);y1=round(v['y']+(r['rect']['bottom']-12)*r['dpr']*v['scale']);y2=round(v['y']+(r['rect']['top']+12)*r['dpr']*v['scale']);l.ui.adb('shell','input','swipe',str(x),str(y1),str(x),str(y2),'450');after=l.ev("document.getElementById('mp-room-slot-list').scrollTop");check('UI-only-ten-slot-direct-touch-scroll',r['count']==10 and after>r['scroll'],{'before':r['scroll'],'after':after});shot('ten-slots-after-swipe');l.ui.back();check('ten-slot-back-keeps-room',l.state()['phase']=='room' and not l.state()['report']['slotsOpen'])
finally:
 l.ev('PcMultiplayerRoomUI.accept=qa125Accept;qa125Accept(qa125Latest);true');l.ui.adb('shell','wm','density','320');wait(lambda s:s['viewport'][0]==1200)
l.tap('mp-room-position');g=l.ev("JSON.stringify({x:document.querySelector('.mp-room-chat-log').getBoundingClientRect().x+20,y:document.querySelector('.mp-room-chat-log').getBoundingClientRect().y+30,d:devicePixelRatio})");v=l.native();l.ui.adb('shell','input','tap',str(round(v['x']+g['x']*g['d']*v['scale'])),str(round(v['y']+g['y']*g['d']*v['scale'])));check('outside-tap-closes-popup-without-leaving',not l.state()['report']['slotsOpen'] and l.state()['phase']=='room')
l.tap('mp-room-position');l.tap('room-leave');l.ui.tap('Return');end=time.time()+15
while time.time()<end:
 try:
  if l.state()['phase']=='lobby':break
 except RuntimeError:pass
 time.sleep(.2)
else:raise RuntimeError('Browser not restored')
check('leave-with-popup-clears-overlay',not l.ev("PcMultiplayerRoomUI.report().slotsOpen") and l.state()['phase']=='lobby')
