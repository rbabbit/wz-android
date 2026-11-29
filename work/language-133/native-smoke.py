"""Small exact-APK menu checks; temporary app locale only, restored in finally."""
from pathlib import Path
import subprocess,json,re,xml.etree.ElementTree as E,hashlib,time,datetime
Q=Path('work/language-133');ADB='C:/Users/punke/AppData/Local/Android/Sdk/platform-tools/adb.exe';PKG='com.rbabbit.warzonetowers.lab'
def adb(*args):return subprocess.check_output([ADB,'-s','emulator-5562',*args],timeout=20)
def dump(name):
 adb('shell','uiautomator','dump','/sdcard/wz-language133.xml');raw=adb('shell','cat','/sdcard/wz-language133.xml');(Q/(name+'.xml')).write_bytes(raw);(Q/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'));return E.fromstring(raw)
def tap(root,label):
 node=next(n for n in root.iter('node') if n.attrib.get('content-desc','').casefold()==label.casefold() or n.attrib.get('text','').casefold()==label.casefold());b=list(map(int,re.findall(r'\d+',node.attrib['bounds'])));adb('shell','input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2))
def texts(root):return [n.attrib['text'] for n in root.iter('node') if n.attrib.get('text')]
start=datetime.datetime.now(datetime.timezone.utc).isoformat();record={'startedUTC':start,'exactAPK':json.loads((Q/'DELIVERY.json').read_text()),'device':'emulator-5562','checks':[],'gameplayTested':False,'seededGameState':False,'CDPFixtureExecuted':False}
original=adb('shell','cmd','locale','get-app-locales',PKG,'--user','0').decode();record['originalAppLocales']=original.strip();assert 'are []' in original
try:
 installed=adb('shell','pm','path',PKG).decode().strip().split('package:')[-1]
 installed_sha=adb('shell','sha256sum',installed).decode().split()[0];assert installed_sha==record['exactAPK']['sha256'];record['installedSHA256']=installed_sha
 for locale,name in [('fr-FR','fr'),('de-DE','de')]:
  adb('shell','cmd','locale','set-app-locales',PKG,'--user','0','--locales',locale);adb('shell','am','force-stop',PKG);adb('shell','am','start','-n',PKG+'/com.rbabbit.blocknight.warzone.MainActivity')
  home=None
  for attempt in range(4):
   home=dump('delivery-home-'+name);labels=texts(home)
   if ('Multijoueur' if name=='fr' else 'Mehrspieler') in labels:break
   time.sleep(.2)
  assert ('Multijoueur' if name=='fr' else 'Mehrspieler') in labels,labels
  record['checks'].append({'screen':'Home','appLocale':locale,'labels':labels,'passed':True})
  if name=='fr':
   tap(home,'Options');settings=dump('delivery-settings-fr');labels=texts(settings)
   assert "Interface d'origine" in labels and 'Roue de commandes' in labels
   record['checks'].append({'screen':'Settings','appLocale':locale,'labels':labels,'passed':True});adb('shell','input','keyevent','4');returned=dump('delivery-home-fr-return');assert 'Multijoueur' in texts(returned)
 record['passed']=True
finally:
 adb('shell','cmd','locale','set-app-locales',PKG,'--user','0');adb('shell','am','force-stop',PKG)
 record['restoredAppLocales']=adb('shell','cmd','locale','get-app-locales',PKG,'--user','0').decode().strip()
 record['restored']=record['restoredAppLocales']==record['originalAppLocales'];record['endedUTC']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 (Q/'runtime-checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':record.get('passed',False),'screens':len(record['checks']),'originalLocaleRestored':record['restored'],'exactAPK':record['installedSHA256']}))
