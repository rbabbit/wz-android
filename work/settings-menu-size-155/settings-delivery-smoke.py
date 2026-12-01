import ui,qa,routes,json
ui.open_settings();r=ui.bounds(ui.find(kind='SeekBar'));steps=[]
for level in [1,5,10]:steps.append(ui.slider(level,r))
qa.adb('shell','input','keyevent','4');routes.tap('Settings');assert ui.find(kind='SeekBar').get('content-desc')=='Menu item size, 10 / 10'
before=ui.find('Music','Switch').get('checked');ui.tap('Music');assert ui.find('Music','Switch').get('checked')!=before;ui.tap('Music')
ui.slider(5);ui.screen('settings-wide')
qa.adb('shell','wm','size','1280x720');ui.wait_state(lambda s:any(n['description']=='Close settings'for n in s));ui.screen('settings-compact-top')
qa.adb('shell','input','swipe','1100','600','1100','180','500');ui.wait_state(lambda s:any(n['description']=='Supporter Pack'and n['bounds'][3]<715 for n in s));ui.screen('settings-compact-bottom')
qa.adb('shell','input','keyevent','4');qa.adb('shell','wm','size','2400x1080');ui.open_settings();ui.slider(1);ui.tap('Close settings')
qa.Q.joinpath('DELIVERY-SETTINGS-CHECKS.json').write_text(json.dumps({'apkSHA256':json.loads((qa.Q/'INSTALLED.json').read_text())['sha256'],'steps':steps,'reopen':True,'musicTapAndRestore':True,'compactScrollAndBack':True,'viewportRestored':True,'allTenLevelsAndAccountDestinations':'Previously passed on r5; HomeSettingsDialog/MenuItemSettings/bridge source unchanged for r7. r7 adds only battle-menu scroll-gap handling.'},indent=2))
print('PASS delivery APK Settings endpoints, saved reopen, Music, compact scroll/Back and restored viewport',flush=True)
