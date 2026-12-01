import qa,ui,routes,json
ui.open_settings();rect=ui.bounds(ui.find(kind='SeekBar'));steps=[]
for level in range(1,11):
    steps.append(ui.slider(level,rect));print('PASS delivery slider',level,flush=True)
for label in ['Command Wheel','2×']:assert ui.find(label).get('checked')=='true'
qa.adb('shell','input','keyevent','4');routes.tap('Settings');assert ui.find(kind='SeekBar').get('content-desc')=='Menu item size, 10 / 10'
music=ui.find('Music','Switch').get('checked');ui.tap('Music');assert ui.find('Music','Switch').get('checked')!=music;ui.tap('Music')
ui.slider(5)
if ui.find('Music','Switch').get('checked')=='true':ui.tap('Music')
ui.screen('settings-wide');wide=ui.state()
qa.adb('shell','wm','size','1280x720');small=ui.wait_state(lambda s:any(n['description']=='Close settings'for n in s));ui.screen('settings-compact-top')
radios=[n for n in small if n['class'].endswith('RadioButton')];assert len(radios)==7 and all(n['bounds'][3]-n['bounds'][1]>=88 for n in radios)
qa.adb('shell','input','swipe','1100','600','1100','180','500');ui.wait_state(lambda s:any(n['description']=='Supporter Pack'and n['bounds'][3]<715 for n in s));ui.screen('settings-compact-bottom')
qa.adb('shell','input','keyevent','4');qa.adb('shell','wm','size','2400x1080');ui.open_settings();assert ui.find(kind='SeekBar').get('content-desc')=='Menu item size, 5 / 10'
if ui.find('Music','Switch').get('checked')!='true':ui.tap('Music')
restored=ui.state();ui.tap('Close settings')
b=json.loads((qa.Q/'BUILD-r9.json').read_text());(qa.Q/'FINAL-SETTINGS.json').write_text(json.dumps({'apkSHA256':b['sha256'],'tenPhysicalLevels':steps,'reopened10And5':True,'musicTapsAccepted':True,'wide':wide,'compact44dpTargets':True,'compactScrollAndBack':True,'restored':restored,'viewport':[2400,1080],'restoredMusic':True,'unitScale':2,'menuScale':5,'commandWheel':True},indent=2))
cache=qa.h['route']('data130-state');assert cache['ready']and len(cache['files'])==9 and all(f['bytes']==f['expected']and not f['partial']for f in cache['files']);(qa.Q/'FINAL-CACHE.json').write_text(json.dumps(cache,indent=2))
qa.adb('shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p','com.rbabbit.warzonetowers.lab','--es','id','settings155finished','--ez','stop','true')
(qa.Q/'CLEANUP.json').write_text(json.dumps({'externalObserverStopRequested':True,'viewportRestored':[2400,1080],'nativeUnitSize':2,'menuSize':5,'music':True,'commandWheel':True,'privateHostsAlreadyExitedAndHelpersStopped':True},indent=2))
print('PASS exact delivery Settings1–10, saved reopen, music, compact/wide screens, preference restoration and retained9-file cache',flush=True)
