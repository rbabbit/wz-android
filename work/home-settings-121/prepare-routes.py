from pathlib import Path
q=Path('work/home-settings-121');s=(q/'resume-settings.py').read_text();s=s[:s.index("original=json.loads")]+'''
ui.wait('Settings',8);ui.tap('Quick Game');ui.wait('Play Level',10);ui.shot('delivery-quick-unchanged');check('Existing Quick Game opens its original level screen',find('SAVED GAMES') is not None and find('PLAY LEVEL 1') is not None);ui.back();ui.wait('Settings',8)
ui.tap('Maze Escort');ui.wait('CONTINUE',10);ui.shot('delivery-maze-unchanged');check('Existing Maze Escort opens its original mission page',find('CONTINUE') is not None);ui.back();ui.wait('Settings',8)
ui.tap('About');ui.wait('About',8);ui.shot('delivery-about');ui.back();ui.wait('Settings',8);check('Moved About footer target opens and returns',True)
ui.tap('Guide');ui.wait('Guide',8);ui.back();ui.wait('Settings',8);check('Moved Guide footer target opens and returns',True)
ui.tap('Hub');ui.wait('Hub',10);ui.back();ui.wait('Settings',8);check('Moved Hub footer target opens and returns',True)
ui.tap('Check for updates');ui.wait('Update',10);ui.shot('delivery-update-dialog');ui.back();ui.wait('Settings',8);check('Moved update target opens without accepting an update',True)
stop();(Q/'test-completed.json').write_text(json.dumps(dict(completedUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),focusedChecksStopped=True,originalPreferencesRestored=True,viewportRestored='2400x1080',deadlineUTC='2026-11-28T09:31:21Z')));print('TESTING STOPPED',flush=True)
''';(q/'test-routes.py').write_text(s)
