import sys,json,time
sys.path.insert(0,'qa/notifications-09999');import check99 as q,fastqa as f
reports=[]
for label,size,density in [('phone','2400x1080','320'),('compact','1280x720','320'),('tablet','2048x1536','240')]:
 q.adb('shell','wm','size',size);q.adb('shell','wm','density',density)
 old=q.evaluate("document.getElementById('warzone-game-frame').contentWindow.__warzoneCommands.report().snapshot.gameTime")
 f.wait("document.getElementById('warzone-game-frame').contentWindow.__warzoneCommands.report().snapshot.gameTime>"+str(old+500),15)
 print(q.evaluate("document.getElementById('warzone-game-frame').contentWindow.WarzoneNotices.show('Notification presentation check','Long mission and unit feedback should wrap clearly within the screen. This diagnostic message does not change units or progress.');true"),flush=True)
 r=q.evaluate("(()=>{let e=document.getElementById('wt-game-notice'),s=getComputedStyle(e),r=e.getBoundingClientRect();return JSON.stringify({viewport:[innerWidth,innerHeight],rect:r.toJSON(),background:s.backgroundColor,color:s.color,border:s.borderColor,visible:!e.hidden});})()")
 assert r['visible'] and r['background']=='rgb(17, 17, 17)' and r['color']=='rgb(244, 244, 244)' and r['rect']['x']>=0 and r['rect']['right']<=r['viewport'][0],r
 reports.append({'size':size,'style':r});q.shot('notice-'+label)
 f.wait("document.getElementById('wt-game-notice').hidden",8)
(q.O/'notice-presentation.json').write_text(json.dumps(reports,indent=2))
q.adb('shell','wm','size','2400x1080');q.adb('shell','wm','density','320')
print('Real timed notice presentation passed',flush=True)
