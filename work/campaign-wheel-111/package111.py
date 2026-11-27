from pathlib import Path
import json,datetime,hashlib,copy,zipfile,shutil
r=Path.cwd();q=r/'work/campaign-wheel-111';rows=[json.loads(l) for l in (q/'checks.jsonl').read_text().splitlines() if l.strip()];passed={x['name'] for x in rows if x['passed']}
required=['Final narration APK installed exactly','Supplied audio bytes unchanged','Final wheel and renderer match verified build','Native Campaign archive load restored','Final APK wheel swap same footprint','Final APK X and Back restore normal wheel','Final APK Campaign save from new wheel','Final APK queue menu action','Final APK players menu action','Final APK music menu action','Final APK help menu action and close','Narration starts and advances','First text touch stops narration','Reopening restarts narration','Scrolling touch stops narration','Leaving app stops narration','Footer click stops narration','Narration completes and releases without looping','Compact narrative scrolls to final line','Compact full-wedge hit regions','Native movement completed at target','Main build opens existing control','Main factory opens existing control','Main research opens existing control','Units drawer opens','All Combat reaches native combat IDs','Patrol handler arms targeting for combat units']
assert not set(required)-passed,set(required)-passed
ended=datetime.datetime.now(datetime.timezone.utc);deadline=datetime.datetime.fromisoformat('2026-11-27T16:51:42+00:00');assert ended<deadline,'Ceiling exceeded: do not claim within budget'
verification={'scope':'Campaign Command Wheel, setup narrative, narration lifecycle, Campaign-only SwiftShader fallback and focused native input/save/load regressions','requiredChecksPassed':required,'otherPassingChecks':sorted(passed-set(required)),'installedAPK_SHA256':json.loads((q/'final-installed-identity.json').read_text())['sha256'],'testStartedUtc':'2026-11-27T15:51:42Z','testCompletedUtc':ended.isoformat(),'deadlineUtc':deadline.isoformat(),'withinOneHourCeiling':True,'seededGameplay':False,'fixture':'Owned5562, retained temporary clean userdata; normal Campaign media download and first-mission units; normal archived checkpoint reused','viewports':['2400x1080','1280x720'],'audioDurationMs':33397,'audioDecodedPlaybackAndLifecycleVerified':True,'physicalSpeakerOutputListenedTo':False,'resolvedFixtureAssertions':[{'name':x['name'],'detail':x.get('detail')} for x in rows if not x['passed']],'fixtureCorrections':'Music used stale child enabled state; effective Android musicState ON/OFF passed. Constructor point used tile corner; exact native centre verified and movement/arrival passed. Earlier viewport/selector/resource-name assumptions corrected; see README.','limits':['No long production or complete-mission run requested or performed.','Untouched Help search keyboard was attempted but not verified; no keyboard-pass claim.','Other modes did not receive the Campaign renderer fallback; Original UI has no new wheel styling.']}
(q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))
base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.110-Quick-Speed-Source.zip');out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.111-Campaign-Menu-Source.zip');apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.111-Campaign-Menu-Test.apk');frozen=Path('C:/timerApp/releases/0.99.111-campaign-menu')
assert not out.exists() and not apk.exists() and not frozen.exists(),'Preserve earlier deliveries'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base)=='4f2144bbaa87de87480984851c32ecd4c1d1431d5b6e0dd5a913d9ee4eb0b345','Base archive changed'
assert 'BUILD SUCCESSFUL' in (q/'build.log').read_text()
source_apk=q/'final111.apk';assert sha(source_apk)==verification['installedAPK_SHA256']
with zipfile.ZipFile(source_apk) as current,zipfile.ZipFile('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.110-Quick-Speed-Test.apk') as old:
 before={i.filename:(i.CRC,i.file_size) for i in old.infolist()};changes=[i.filename for i in current.infolist() if i.filename.startswith('assets/') and before.get(i.filename)!=(i.CRC,i.file_size)]
 assert {n for n in changes if not n.startswith('assets/dexopt/')}=={'assets/warzone/ui/command-wheel.js','assets/warzone/ui/command-wheel.css','assets/warzone/index-campaign.html'},changes
 for name in json.loads((q/'changed-files.json').read_text()):
  if '/assets/' in name:assert current.read('assets/'+name.split('/assets/')[1])==(r/name).read_bytes(),name
 assert hashlib.sha256(current.read(json.loads((q/'audio-apk-entry.json').read_text())[0])).hexdigest()==json.loads((q/'intro-audio.json').read_text())['sha256']
names=set(json.loads((q/'changed-files.json').read_text()))
names.update(['AGENTS.md','README-CAMPAIGN-MENU-0.99.111.md','docs/qa/TERRAIN-RENDERING-AND-TEST-WORKFLOW-2026-11-27.md'])
for p in q.iterdir():
 if p.is_file() and p.suffix.lower() in {'.py','.js','.json','.jsonl','.md','.log','.png','.xml','.zip'}:names.add(p.relative_to(r).as_posix())
names.update(['work/campaign-wheel-111/probe-audio/src/WheelProbe.java','work/campaign-wheel-111/probe-audio/AndroidManifest.xml','work/campaign-wheel-111/probe-audio/build-probe.py'])
for n in names:assert (r/n).is_file() and (r/n).suffix.lower() not in {'.apk','.img','.qcow2','.jks','.keystore','.key','.pem','.class'},n
frozen.mkdir();shutil.copyfile(source_apk,frozen/apk.name);shutil.copyfile(source_apk,apk);assert sha(apk)==verification['installedAPK_SHA256']
delivery={'version':'0.99.111','apk':str(apk),'apkSHA256':sha(apk),'source':str(out),'normalDemoAds':True,'retainedSigningIdentity':True,'exactInstalledApk':True,'runtimeVerified':True,'runtimeScope':verification['scope'],'testsWithinCeiling':True,'testCompletedUtc':verification['testCompletedUtc'],'publication':False,'changedAssets':changes,'rawNarrationSource':json.loads((q/'intro-audio.json').read_text()),'limitations':verification['limits']+['Native audio playback lifecycle verified; emulator host audio muted, physical speaker output not listened to.']}
manifest={n:sha(r/n) for n in sorted(names)}
(q/'source-overlay-files.json').write_text(json.dumps(sorted(names),indent=2))
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,entry in enumerate(entries):
  if entry.filename in names:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir
  raw.seek(entry.header_offset);clone=copy.copy(entry);clone.header_offset=new.fp.tell();left=end-entry.header_offset
  while left:
   block=raw.read(min(4*1024*1024,left));assert block;new.fp.write(block);left-=len(block)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for name in sorted(names):new.write(r/name,name)
 new.writestr('CAMPAIGN-MENU-111-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2));new.writestr('CAMPAIGN-MENU-111-DELIVERY.json',json.dumps(delivery,indent=2))
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest,name
 assert z.read('app/src/main/res/raw/project_introduction.ogg')==(r/'app/src/main/res/raw/project_introduction.ogg').read_bytes()
delivery.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True,sourceOverlayFiles=len(names))
(q/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'VERIFICATION.json').write_bytes((q/'VERIFICATION.json').read_bytes())
print(json.dumps(delivery,indent=2),flush=True)
