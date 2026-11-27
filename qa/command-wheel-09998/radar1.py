import check98 as q,cwqa as c,json,time
q.ui.back()
before=q.evaluate("(()=>{const g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({touch:g.__kalaWarzoneTouch.report().radarTaps,view:g.WarzoneTerrain.view(),radar:window.WarzoneCommandWheel.report().radar,host:[window.innerWidth,window.innerHeight]});})()")
r=before['radar'];x=(r['left']+r['width']*.5)*2400/before['host'][0];y=(r['top']+r['height']*.75)*1080/before['host'][1];q.adb('shell','input','tap',str(round(x)),str(round(y)));end=time.monotonic()+8
while time.monotonic()<end:
 after=q.evaluate("(()=>{const g=document.getElementById('warzone-game-frame').contentWindow;return JSON.stringify({touch:g.__kalaWarzoneTouch.report().radarTaps,view:g.WarzoneTerrain.view()});})()")
 if after['touch']>before['touch']:break
 time.sleep(.2)
(q.O/'radar-touch-1.json').write_text(json.dumps({'before':before,'after':after,'nativeTapCountIncreased':after['touch']>before['touch'],'viewChanged':after['view']!=before['view']},indent=2));print({'nativeTapCountIncreased':after['touch']>before['touch'],'viewChanged':after['view']!=before['view']},flush=True);q.shot('radar-tap-1')
