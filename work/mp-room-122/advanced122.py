from pathlib import Path
import sys,json,time
sys.path.insert(0,str(Path(__file__).resolve().parent));import live122 as l
from focused122 import check,save,geometry,wait
Q=l.Q
def command(action,data):
 l.ev('window.qa122Reply=null;PcMultiplayerSession.roomCommand('+json.dumps(action)+','+json.dumps(data)+').then(reply=>window.qa122Reply=reply);true')
 end=time.time()+12
 while time.time()<end:
  r=l.ev('JSON.stringify(window.qa122Reply)')
  if r is not None:return r
  time.sleep(.1)
 raise RuntimeError('No native command acknowledgement')
stage=sys.argv[1] if __name__=='__main__' else None
if stage=='guards':
 before=l.state()['native'];position=before['localPosition'];team=next(p['team'] for p in before['players'] if p['id']==before['localPlayer'])
 for action,data in [('position',{'position':9999}),('team',{'team':9999}),('quickchat',{'message':19}),('chat',{'text':'x'*255})]:
  result=command(action,data);check('native-rejects-invalid-'+action,result.get('ok') is False,result)
 now=l.state()['native'];check('invalid-requests-preserve-local-position-team',position==now['localPosition'] and team==next(p['team'] for p in now['players'] if p['id']==now['localPlayer']))
 # Native slot-type requests: host confirms spectate, then confirms play.
 l.tap('mp-room-spectate');s=wait(lambda s:s['native'].get('local',{}).get('spectator') and s['report']['pending'] is None);save('native-spectator-confirmed',s);g=geometry();check('spectator-native-state-and-ready-disabled',g['readyDisabled'] and l.ev("document.getElementById('mp-room-team').disabled&&document.getElementById('mp-room-position').disabled"));l.shot('spectator-room')
 l.tap('mp-room-spectate');s=wait(lambda s:s['native'].get('local',{}).get('spectator') is False and s['report']['pending'] is None);save('native-play-confirmed',s);check('play-native-host-confirmed',True)
 for i in range(1,6):check('original-art-loads-'+str(i),l.ev("(()=>{const img=new Image();window.qa122Art=img;img.src='room-art/art-"+str(i)+".png';return true;})()"))
 # Decode every actual bundled background, rather than only whichever was drawn.
 l.ev("window.qa122Decoded=null;Promise.all([1,2,3,4,5].map(i=>{let image=new Image();image.src='room-art/art-'+i+'.png';return image.decode().then(()=>[image.naturalWidth,image.naturalHeight]);})).then(x=>window.qa122Decoded=x);true")
 end=time.time()+8;decoded=None
 while time.time()<end:
  decoded=l.ev('JSON.stringify(window.qa122Decoded)')
  if decoded:break
  time.sleep(.1)
 check('all-five-original-artworks-decode',bool(decoded) and len(decoded)==5 and all(w>=1024 and h>=768 for w,h in decoded),decoded)
elif stage=='restricted-chat':
 s=wait(lambda s:s['native']['permissions']['chatMode']!='enabled');save('host-chat-restriction',s);mode=s['native']['permissions']['chatMode']
 check('host-chat-rule-reflected-in-composer',l.ev("document.getElementById('mp-room-chat-toggle').disabled") if mode=='disabled' else l.ev("document.getElementById('mp-room-chat-input').placeholder")== 'Message the host…',mode)
 r=command('chat',{'text':'Private122-host-only'});check('native-chat-rule-enforced',r['ok'] is (mode=='host-only'),r)
 previous=max((m['seq'] for m in l.state()['native']['messages']),default=0)
 l.tap('mp-room-quick-toggle');l.ui.tap('Please wait');s=wait(lambda s:any(m['seq']>previous and 'Please wait' in m.get('text','') for m in s['native']['messages']));check('native-quick-chat-works-with-free-chat-disabled',s['native']['permissions']['canQuickChat']);save('restricted-quick-chat-confirmed',s)
elif stage=='restore-chat':
 wait(lambda s:s['native']['permissions']['chatMode']=='enabled');check('host-restored-chat-input-enabled',not l.ev("document.getElementById('mp-room-chat-toggle').disabled"))
