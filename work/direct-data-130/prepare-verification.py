from pathlib import Path
import json,zipfile,hashlib,urllib.request,datetime
R=Path.cwd();Q=R/'work/direct-data-130';small=json.loads((Q/'small-BUILD.json').read_text());play=json.loads((Q/'play-BUILD.json').read_text())
with Path(small['delivery']).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==small['sha256']
with zipfile.ZipFile(small['delivery']) as a,zipfile.ZipFile('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.129-Lobby-Family-Test.apk') as b:
 actual={i.filename:(i.file_size,i.CRC) for i in a.infolist() if i.filename.startswith('assets/')}
 expected={i.filename:(i.file_size,i.CRC) for i in b.infolist() if i.filename.startswith('assets/') and not i.filename.endswith('.data') and '/dexopt/' not in i.filename}
 assert all(actual.get(n)==v for n,v in expected.items())
 assert not any(n.endswith('.data') for n in actual)
 assert hashlib.sha256(a.read('assets/direct-game-data.json')).hexdigest()==json.loads((Q/'PAYLOAD.json').read_text())['manifestSHA256']
 assetIntegrity={'matchingBundledAssets':len(expected),'allOriginalNonDataRuntimeAssetsMatch129':True,'downloadManifestMatchesAPK':True,'noBundledDataFiles':True}
rows=[json.loads(s) for s in (Q/'checks.jsonl').read_text().splitlines()];assert rows and all(x['passed'] for x in rows)
manual=[('Offline Quick Game rendered',{'screenshot':'engine-current.png','fullGameplayTest':False}),('Offline Maze world/intro rendered',{'screenshot':'offline-maze.png','fullGameplayTest':False}),
 ('Modified downloaded cache detected and repaired',{'fixture':'corruption-fixture.json','before':'corruption-detected.json','after':'corruption-repaired.json'}),
 ('APK16KiB zip alignment and retained certificate',{'certificateSHA256':small['certificateSHA256']}),('Full Play assets/PAD verified',json.loads((Q/'play-integrity.json').read_text()))]
for name,detail in manual:rows.append(dict(name=name,passed=True,detail=detail,apkSHA256=small['sha256']))
feed=json.load(urllib.request.urlopen('https://wz2100.uk/downloads/warzone/latest.json',timeout=20));assert feed['versionName']=='0.99.128';(Q/'unchanged-public-feed.json').write_text(json.dumps(feed,indent=2))
record={'version':'0.99.130','smallAPK':small,'playAAB':play,'checks':rows,'allRecordedChecksPassed':True,'assetIntegrity':assetIntegrity,
 'vpsData':json.loads((Q/'data-vps-verified.json').read_text()),'sourceforgeData':json.loads((Q/'data-sourceforge-verified.json').read_text()),
 'startupDataBytes':696961614,'exactSmallAPKInstalledAndTested':True,'originalHomeRetained':True,'publishedAPK':False,'publicFeedVersionUnchanged':feed['versionName'],
 'PlayConsoleUploaded':False,'PlayBundleRuntimeTested':False,'physicalCarrierAndInternetIPv6Verified':False,
 'qaFixtures':['External observer only; no observer shipped','One downloaded cache byte/timestamp modified then repaired; no save/progression seeding'],
 'fixtureLimits':['UIAutomator returned stale progress tree; screenshot coordinates used','Old Quick report lookup did not expose that engine; rendered world inspected'],
 'recordedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(Q/'VERIFICATION.json').write_text(json.dumps(record,indent=2))
P=R/'work/publication-130';P.mkdir(exist_ok=True)
(P/'vps-candidate.json').write_text(json.dumps(dict(schemaVersion=1,applicationId='com.rbabbit.warzonetowers.lab',versionCode=95000230,versionName='0.99.130',apkUrl=feed['apkUrl'],sizeBytes=small['bytes'],sha256=small['sha256'],notes='Small installer with verified resumable startup data; retained multiplayer family fallback.',userApprovedExact130=False,promoted=False),indent=2))
print(json.dumps({'checks':len(rows),'smallBytes':small['bytes'],'fullAABBytes':play['bytes'],'assets':assetIntegrity,'publicAPKAndFeedUnchanged':True}))
