import ui,qa,json
ui.open_settings();original=ui.state();records=[]
for level in range(1,11):
    record=ui.slider(level);ui.tap('Close settings');ui.open_settings()
    saved=ui.find(kind='SeekBar').get('content-desc');assert saved=='Menu item size, '+str(level)+' / 10'
    record['reopened']=saved;records.append(record);print('PASS saved menu size',level,flush=True)
for choice in ['Original UI','Command Wheel','5×','1×','2×']:
    ui.tap(choice);assert ui.find(choice).get('checked')=='true';ui.tap('Close settings');ui.open_settings();assert ui.find(choice).get('checked')=='true'
    print('PASS saved choice',choice,flush=True)
music=ui.find('Music','Switch').get('checked');ui.tap('Music')
assert ui.find('Music','Switch').get('checked')!=music
ui.tap('Close settings');ui.open_settings();assert ui.find('Music','Switch').get('checked')!=music
ui.slider(5);ui.screen('settings-wide');final=ui.state()
qa.Q.joinpath('SETTINGS-CHECKS.json').write_text(json.dumps({'original':original,'tenLevels':records,'musicBefore':music,'final':final,'physicalNativeTaps':True},indent=2))
print('PASS Settings persistence, all ten steps, interface, unit size and music',flush=True)
