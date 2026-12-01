import ui,qa,routes,json
ui.open_settings();initial=ui.state();records=[];rect=ui.bounds(ui.find(kind='SeekBar'))
for level in range(1,11):
    record=ui.slider(level,rect)
    if level in [1,5,10]:
        qa.adb('shell','input','keyevent','4');routes.tap('Settings');saved=ui.find(kind='SeekBar').get('content-desc');assert saved=='Menu item size, '+str(level)+' / 10';record['reopened']=saved
    records.append(record);print('PASS final APK native menu size',level,flush=True)
for choice in ['Original UI','Command Wheel','3×','2×']:
    ui.tap(choice);assert ui.find(choice).get('checked')=='true';print('PASS final APK choice',choice,flush=True)
music=ui.find('Music','Switch').get('checked');ui.tap('Music');changed=ui.find('Music','Switch').get('checked');assert changed!=music
qa.adb('shell','input','keyevent','4');routes.tap('Settings');assert ui.find('Music','Switch').get('checked')==changed
ui.tap('Music');assert ui.find('Music','Switch').get('checked')==music
ui.slider(5);ui.screen('settings-wide');final=ui.state()
qa.Q.joinpath('SETTINGS-CHECKS.json').write_text(json.dumps({'apkSHA256':json.loads((qa.Q/'INSTALLED.json').read_text())['sha256'],'initial':initial,'tenLevels':records,'musicBefore':music,'musicAfter':changed,'final':final,'physicalNativeTaps':True},indent=2))
print('PASS final APK Settings, ten steps, reopen, interface/unit choices and Music tap/persistence',flush=True)
