import sys,json,time,zipfile
sys.path.insert(0,'qa/notifications-live-100');import check100 as q
(q.O/'private').mkdir(exist_ok=True)
for profile in ['towers-saved-games','campaign-saved-games']:
 token='export'+profile;q.adb('shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p','com.rbabbit.warzonetowers.lab','--es','id',token,'--es','exportProfile',profile);time.sleep(.2);paths=json.loads(q.adb('shell','cat','/sdcard/Android/data/com.rbabbit.warzonetowers.lab/files/cw-qa-'+token+'.json'))
 for path in paths:
  dest=q.O/'private'/path.split('/')[-1];q.adb('pull',path,str(dest))
  with zipfile.ZipFile(dest) as z:
   m=json.loads(z.read('metadata.json'));print({k:m.get(k) for k in ['id','session','mapName','nativeLevel','wave','gameTime','savedAt']})
q.ui.tap('Multiplayer');q.ui.wait('Refresh',25);print(q.ui.labels()[-18:])
