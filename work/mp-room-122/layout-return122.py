from pathlib import Path
import sys,json,time
sys.path.insert(0,str(Path(__file__).resolve().parent));import live122 as l
from focused122 import check,save,geometry,wait
Q=l.Q
def leave(stay=False):
 l.tap('room-leave');labels=l.ui.labels(l.ui.tree());check('leave-dialog-has-stay-return',any(x[0]=='Stay' for x in labels) and any(x[0]=='Return' for x in labels),labels)
 l.ui.tap('Stay' if stay else 'Return')
 if stay:check('stay-preserves-native-room',l.state()['phase']=='room');return
 wait(lambda s:s['phase']=='lobby' and not s['report']['visible']);check('return-restores-native-room-list',not l.native()['sessionActive'])
stage=sys.argv[1]
if stage=='layout':
 real=l.state()['native']
 # Disclosed UI-only snapshot: no native player/rule changes or network request.
 fixture=json.loads(json.dumps(real));fixture['mapName']='VeryLongMapName_'*12
 for player in fixture['players']:player['name']='VeryLongPlayerName'*8
 code="(()=>{const actual="+json.dumps(real)+",fixture="+json.dumps(fixture)+";PcMultiplayerRoomUI.accept(fixture);const name=document.querySelector('.mp-room-player-name'),map=document.getElementById('mp-room-map'),capacity=document.getElementById('mp-room-capacity'),rail=document.querySelector('.mp-room-controls');const result={nameEllipsis:name.scrollWidth>name.clientWidth,mapEllipsis:map.scrollWidth>map.clientWidth,capacityVisible:capacity.getBoundingClientRect().right<=rail.getBoundingClientRect().right};PcMultiplayerRoomUI.accept(actual);return JSON.stringify(result);})()"
 result=l.ev(code);check('long-map-and-player-names-ellipsis-capacity-preserved',all(result.values()),result)
 blind=json.loads(json.dumps(real));blind['blind']=True
 result=l.ev("(()=>{const actual="+json.dumps(real)+",fixture="+json.dumps(blind)+";PcMultiplayerRoomUI.accept(fixture);const result={rows:document.querySelectorAll('.mp-room-player').length,readyDisabled:document.getElementById('mp-room-ready').disabled};PcMultiplayerRoomUI.accept(actual);return JSON.stringify(result);})()")
 check('blind-presentation-hides-other-names-keeps-native-full-ready-count',result['rows']==1 and result['readyDisabled'] is False,result)
 l.shot('final-normal-phone')
 l.ui.adb('shell','wm','density','480');wait(lambda s:s['viewport'][0]==800);g=geometry();save('compact-phone-geometry',g);l.shot('final-compact-phone');check('compact-phone-no-horizontal-overflow',l.ev("document.documentElement.scrollWidth<=innerWidth") and g['chat']['width']>500,g)
 # Real touch swipe on the controls, not a down-arrow dependency.
 l.ui.adb('shell','input','swipe','1880','850','1880','250','350');value=l.ev("document.querySelector('.mp-room-controls').scrollTop");check('compact-controls-touch-scroll',value>0,value)
 l.ui.adb('shell','wm','density','320');wait(lambda s:s['viewport'][0]==1200);l.ev("document.querySelector('.mp-room-controls').scrollTop=0;true");check('normal-phone-layout-restored',geometry()['size'][0]==1200)
 l.tap('mp-room-quick-toggle');l.ui.tap('Reactions');before=l.ev("document.getElementById('mp-room-quick').scrollTop");r=l.ev("JSON.stringify(document.getElementById('mp-room-quick').getBoundingClientRect().toJSON())");view=l.native();x=round((r['left']+r['width']/2)*2);y1=round(view['y']+(r['bottom']-20)*2);y2=round(view['y']+(r['top']+60)*2)
 l.ui.adb('shell','input','swipe',str(x),str(y1),str(x),str(y2),'400');after=l.ev("document.getElementById('mp-room-quick').scrollTop");l.shot('quick-reactions-after-swipe');check('quick-chat-reactions-direct-touch-scroll',after>before,{'before':before,'after':after});l.ui.adb('shell','input','keyevent','4');wait(lambda s:not s['report']['quickOpen']);check('quick-chat-back-keeps-room',l.state()['phase']=='room')
elif stage=='returns':
 leave(True);entries=[]
 for i in range(3):
  s=l.state();entries.append(s['report']['art']);leave();s=l.join();check('room-reentry-'+str(i+1),s['native']['ready'] and s['report']['visible']);check('background-no-immediate-repeat-'+str(i+1),s['report']['art']!=entries[-1],{'before':entries[-1],'after':s['report']['art']});save('reentry-'+str(i+1),s)
 l.shot('final-after-reentries');save('reentries-complete',l.state())
elif stage=='leave':leave()
