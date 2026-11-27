import sys,time,json
sys.path.insert(0,'qa/notifications-live-100');import check100 as q
root='/sdcard/Android/data/com.rbabbit.warzonetowers.lab/files/'
def custom(token,**args):
 cmd=['shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p','com.rbabbit.warzonetowers.lab','--es','id',token]
 for k,v in args.items():cmd+=['--es',k,v]
 q.adb(*cmd);time.sleep(.2);return json.loads(q.adb('shell','cat',root+'cw-qa-'+token+'.json'))
print(custom('backupPrefs100',backupPrefs100='1'));q.adb('pull',root+'qa100-game-prefs-backup.json',str(q.O/'private/qa100-game-prefs-backup.json'))
for n in ['02','03']:
 leaf='wt_100000000000000000000000000000'+n+'.zip';q.adb('push',str(q.O/'private'/leaf),root+leaf);print(custom('import'+n,importFile=leaf,profile='towers-saved-games'))
q.ui.wait('Home, Warzone');q.ui.tap('Towers');q.ui.tap('Open saved games on this phone');q.ui.tap('Load QA100 victory boundary, EASY · Wave 15 / 15');end=time.monotonic()+80;states=[];last=''
while time.monotonic()<end:
 try:r=q.evaluate("(()=>{let g=document.getElementById('warzone-game-frame')?.contentWindow;return JSON.stringify({host:g?.__towersHtml?.report?.(),wave:g?.__warzoneTowersWaves?.report?.().snapshot?.phase});})()")
 except Exception:continue
 sig=str(r)
 if sig!=last:states.append(r);last=sig
 if r and (r.get('wave')=='victory' or (r.get('host') or {}).get('result')):q.shot('35-real-native-victory');print(r,flush=True);break
 time.sleep(.3)
(q.O/'victory-boundary-observed.json').write_text(json.dumps(states[-12:],indent=2));q.shot('36-victory-native-result-screen');print(q.ui.labels()[-9:])
