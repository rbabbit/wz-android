from pathlib import Path
import json,shutil
Q=Path(__file__).resolve().parent;R=Q.parents[1];O=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs')
b=json.loads((Q/'BUILD-r9.json').read_text());sha=b['sha256'];checks=json.loads((Q/'GAME-CHECKS.json').read_text());latest={(v['mode'],v['check']):v for v in checks if v['apkSHA256']==sha}
modes={}
for mode,level in [('towers',1),('quick',5),('maze',10)]:
    rows=[v for(k,n),v in latest.items()if k==mode];assert rows and all(v['passed']for v in rows)
    for name in ['direct close/reopen 2','reopened complete visible pictures']:assert latest[(mode,name)]['passed']
    if mode!='towers':assert latest[(mode,'per-card Info opens correct native report')]['passed']
    modes[mode]={'passed':True,'level':level,'checks':len(rows),'apkSHA256':sha}
for name in ['build approved two by two','physical scroll preserves card dimensions']:assert latest[('mp',name)]['passed']
order=json.loads((Q/'physical-native-order.json').read_text());assert order['apkSHA256']==sha and (Q/'physical-native-completed.json').exists()
settings=json.loads((Q/'FINAL-SETTINGS.json').read_text());assert settings['apkSHA256']==sha and len(settings['tenPhysicalLevels'])==10
assert json.loads((Q/'INSTALLED.json').read_text())['sha256']==sha
assert json.loads((Q/'APK-SOURCE-MATCH.json').read_text())['apkSHA256']==sha
comparison=json.loads((Q/'MP-UNIT1-COMPARISON.json').read_text());assert not comparison['survived75Seconds'] and all(not v.get('buildOpen',False)and v.get('previews',0)==0 for v in comparison['samples'])
assert 'Synch error' in (Q/'MP-SYNC-1X-NO-MENU.log').read_text()
observer=(Q/'final-towers-observer.log').read_text(errors='replace');assert 'external wheel observer stopped'in observer
cleanup=json.loads((Q/'CLEANUP.json').read_text());cleanup['externalObserverStopped']=True;(Q/'CLEANUP.json').write_text(json.dumps(cleanup,indent=2))
record={'version':b['version'],'versionCode':b['versionCode'],'apkSHA256':sha,'device':'emulator-5562','settingsAllTenLevels':True,'wideAndCompactSettings':True,'savedPreferencesAndMusic':True,'realNativeOrderCompleted':True,'seededUnitsOrProgression':False,'modes':modes,'multiplayer':{'menuSize':5,'realPicturesTwoByTwo':True,'physicalScroll':True,'selectionReopenReturn':'unverified: private match ended with game-time CRC synchronization errors','normal1xWithoutBuildOrPreviewsAlsoDisconnected':True,'underlyingCause':'unproven','fullyVerified':False},'allOtherSharedGameLaunchPagesUseSameSizeService':True,'nativeGameEnginesAndNineCachePayloadsUnchanged':True,'publicationPerformed':False,'cleanup':cleanup}
(Q/'VERIFICATION.json').write_text(json.dumps(record,indent=2));O.mkdir(parents=True,exist_ok=True)
apk=O/'Warzone-2100-Android-0.99.155-Settings-Menu-Size-Test.apk';assert not apk.exists();shutil.copy2(b['candidate'],apk)
for src,dst in [('VERIFICATION.json','Settings-Menu-Size-0.99.155-Verification.json'),('settings-wide.png','Settings-0.99.155.png'),('settings-compact-top.png','Settings-0.99.155-Compact.png'),('settings-compact-bottom.png','Settings-0.99.155-Compact-Scrolled.png')]:shutil.copy2(Q/src,O/dst)
notes='''# Settings/menu size0.99.155 — local test

Implemented the approved full-screen parchment Settings, filled selections, labelled Music switch, stacked account rows and separate persisted menu-picture/card size1–10.1 is normal,5 preserves large2×2,10 is largest. World-unit size remains separate. Native card gaps and tier-picker full-height dragging are repaired.

The exact signed delivery APK was installed and hash-matched in owned emulator5562. Settings1–10, saved reopening, Music, wide/compact screens, and Towers/Quick/Maze pictures, physical scrolling, selection, Info where supported and repeated close/reopen passed. A real order using existing native trucks completed. No units/progression were seeded. Other shared modes use identical UI assets; not every mission/mode was replayed.

MP pictures,2×2 geometry and physical scrolling passed. The private desktop4.7 match then ended with game-time CRC synchronization errors. A normal1× control also disconnected before Build opened, with zero menu previews. The cause remains unproven; MP selection, reopening and return checks remain unverified. This is not a claim that multiplayer or the whole app is fully tested.

Game engines, structure-clearance changes and all nine retained cache payloads are unchanged. Prior APK/source/saves are preserved. Native unit2×, Command Wheel, Music ON, menu size5 and2400×1080 were restored. Private hosts and the external observer were stopped. No publication/upload/feed change.

The complete matching source archive is supplied separately with CRC/hash verification and no signing keys. Full missions, later waves, purchases/sign-in, public-network regression and audible playback were not tested.
'''
(O/'Settings-Menu-Size-0.99.155-Notes.md').write_text(notes,encoding='utf-8')
print('PASS delivery verification gates; APK, screenshots and notes copied. MP limitation explicitly retained.',flush=True)
