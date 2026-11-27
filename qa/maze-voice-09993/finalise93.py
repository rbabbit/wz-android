from pathlib import Path
import json,hashlib,shutil,zipfile
from PIL import Image,ImageDraw,ImageFont
R=Path.cwd();Q=R/'qa/maze-voice-09993'
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
probe=json.loads((Q/'probe-result.json').read_text());assert probe['passed'] and len(probe['nativePreparedClips'])==138
normal=json.loads((Q/'normal-journey.json').read_text());assert all(normal[k] for k in ['briefingStarted','backgroundPauseResume','beginStopsBriefing','firstNativeRadioStartedAndCompleted','cancelRestoresInput','returnStopsAndRestoresMenu'])
repeat=json.loads((Q/'repeat.json').read_text());assert repeat['repeatStartsFreshBriefing'] and repeat['naturalBriefingCompletion'] and repeat['remainsAtBriefingUntilBegin']
for mode in ['compact','tablet']:
 doc=json.loads((Q/(mode+'.json')).read_text());assert doc['briefingTextAndBeginVisible'] and doc['narrationStarted'] and doc['beginAndReturnWork']
assert json.loads((Q/'other-mode.json').read_text())['mazeNarrationDidNotStart']
budget=json.loads((Q/'budget.json').read_text());assert budget['usedSeconds']<1200
apk=R/'app/build/outputs/apk/release/app-release.apk';installed=json.loads((Q/'installed.json').read_text());assert digest(apk)==installed['sha256'] and installed['matches']
fallback=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.92-Loading-InGame-Test.apk');assert digest(fallback)=='3afa9adb26452357549f1922182a8d4b892a417821f3a9b9920a863665f06241'
with zipfile.ZipFile(fallback) as old,zipfile.ZipFile(apk) as new:
 oldnames=set(old.namelist());changed=[]
 for e in old.infolist():
  if e.filename.startswith(('assets/','lib/','res/')) and not e.filename.startswith('assets/dexopt/'):
   n=new.getinfo(e.filename)
   if (e.CRC,e.file_size)!=(n.CRC,n.file_size):changed.append(e.filename)
 added=[e.filename for e in new.infolist() if e.filename.startswith(('assets/','lib/','res/')) and e.filename not in oldnames]
 assert set(changed)=={'assets/warzone/world-build.js','assets/warzone/maze-campaign.json'},changed
 assert len(added)==139 and all(n.startswith('assets/warzone/maze-voice/') for n in added),added
 assert all(new.getinfo(n).compress_type==0 for n in added if n.endswith('.ogg'))
 (Q/'asset-comparison.json').write_text(json.dumps({'modifiedExistingAssets':changed,'newAssets':added,'newOggFiles':138,'nativeGameDataLibrariesAndCompiledArtworkUnchanged':True},indent=2))
dest=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.93-Maze-Voice-Test.apk');assert not dest.exists();shutil.copyfile(apk,dest);assert digest(dest)==installed['sha256']
pack=Path('C:/Users/punke/Downloads/Warzone-2100-Maze-Prunella-OGG-0.99.93.zip');assert not pack.exists();voices=R/'app/src/main/assets/warzone/maze-voice'
with zipfile.ZipFile(pack,'w',zipfile.ZIP_STORED) as z:
 for p in sorted(voices.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(voices).as_posix())
with zipfile.ZipFile(pack) as z:assert z.testzip() is None
proof=Image.new('RGB',(1600,1160),'#151718');draw=ImageDraw.Draw(proof);font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',20)
for i,(filename,label) in enumerate([('mission1-briefing.png','Exact APK: full-stop briefing and voice start'),('mission1-first-radio-state.png','Exact APK: first native ambush radio'),('compact-briefing.png','Compact phone: 1280 x 720'),('tablet-briefing.png','Tablet: 2048 x 1536')]):
 im=Image.open(Q/filename).convert('RGB');im.thumbnail((780,520));x=i%2*800;y=i//2*580;draw.text((x+10,y+8),label,font=font,fill='#eee');proof.paste(im,(x+(800-im.width)//2,y+42+(520-im.height)//2))
proof.save(Q/'delivery-proof.jpg',quality=91)
audio=json.loads((Q/'audio-validation.json').read_text())
verification=f'''# Maze voice0.99.93 — observed verification

Installed exact non-debuggable release APK. Installed SHA256 matches delivery. Same local test certificate as .92 (4499efe00477c7c724c06a1dd96f935864548665c13ab5e2bd0a9c0f83f7cb15). Retained .92 fallback APK/source and app data. No publication or update-feed changes.

Content:15 opening briefings,97 story radio lines,10 reinforcement lines,15 debriefs,one common failure line. All138 clips use Prunella. All spoken commas replaced with full stops and sentence capitals. Displayed mission/story subtitles match the submitted text. Every returned word is assigned to a clip by actual returned timestamps with consonant handles; all resulting Vorbis files fully decoded on the host. No redistributed original Warzone cue, radio effects or other stock voices added. No speed/pitch edits. Fifteen synthesis calls used15 credits (589 to574); no retries or extra auditions. Original fifteen WAV masters retained and included in complete source under audio-masters.

Assets:138 mono22.05kHz OGG clips total{audio['oggBytes']:,} bytes. No narration WAV files bundled. Native MediaPlayer streams uncompressed OGG ZIP entries. The original native libraries/game data and compiled artwork entries match .92; only world-build.js and maze-campaign.json changed among existing bundled game assets.

Native asset/lifecycle fixture: an external same-signer instrumentation APK ran against the exact installed release. It prepared all138 assets with Android MediaPlayer and checked durations; it exercised background/dialog pause-resume, queued/deduplicated radio, interruption by a debrief, and stopping/clearing on exit. This fixture used production class methods in isolation. It did not seed gameplay, unlock missions, write saves/progress or ship in the delivery app. The helper was removed after passing. Preparing later-mission assets is not a claim of playing later missions.

Normal gameplay: actual Mission1 briefing voice started; Android Home paused it and return resumed it; Begin stopped it. The first native ambush line queued, started and completed once. Native convoy reached route2/11 with four carriers alive. Return/Cancel restored input and Return restored the Maze menu. Re-entry started a fresh briefing; waiting for natural completion kept Begin available and did not auto-start the mission. No fabricated win/loss or later-mission progression was used.

Layouts:actual2400x1080/density320,1280x720/density320 and2048x1536/density240 captures inspected. All briefing text/Begin fit. Compact and tablet Begin/Return worked and narration started. Compact resize produced stale WebView accessibility coordinates although the screenshot was correct; the corrected fixture used the visible Begin bounds. Tablet accessibility geometry was checked against its screenshot. Quick Game reached its normal HUD and returned without a Maze voice starting.

Fixture corrections:the first journey used an exact changing countdown label and an aria label not exposed by this WebView hierarchy. It stopped there; prior successful narration checks were preserved, and the same native run completed the radio/Return checks. One opportunistic hierarchy dump overlapped an active fixture and was killed; no app crash occurred. No repeated travel/rebuild fixture was used. These are not product failures or passing checks by themselves.

Budget:recorded{budget['usedSeconds']:.3f} seconds, including an explicitly conservative60-second manual-review allowance, below1200 seconds. This is the test-budget record, not a claim of precise manual timing. Only owned headless emulator5562 was operated. Display overrides restored to1080x2400/density320/free rotation0; app force-stopped at end. Existing saves/releases preserved. No purchase/account/physical-device/public-room actions.

Limits:normal gameplay through later missions and later reinforcement/victory/failure events was not played through. Their OGG assets were host-decoded and Android-prepared; result/queue lifecycle was tested separately with the external fixture. This model cannot listen to audio. Pronunciation/tone acceptance rests on the user's approved Prunella samples and subsequent listening; native playback events and file/timing integrity were verified. Existing dark emulator terrain and unknown Maze music-mode warning predate this change and were not modified.
'''
(Q/'verification.md').write_text(verification)
(R/'README-MAZE-VOICE-0.99.93.md').write_text('''# Warzone2100 Android0.99.93 — Maze Prunella narration test

Prunella voices all fifteen Maze missions:opening briefings,story/reinforcement radio,debriefs and common failure. Commas are replaced with full stops in narration and displayed story copy. All138 clips are offline mono22.05kHz Vorbis OGG,about3.5MB total; no WAV narration in APK. No original Warzone intro or effects. Native player queues radio once,interrupts for results,stops on Begin/exit and suspends during background/Return dialogs.

Normal local test APK and complete matching source only. No publication authorized. See qa/maze-voice-09993/verification.md for observed normal Mission1/compact/tablet/other-mode checks and separate same-signer asset/lifecycle fixture. All138 clips Android-prepared; later mission gameplay was not played through. Model cannot audition audio. Existing .92 fallback,saves and native engines/maps/data retained.

Audio provenance:qa/maze-voice-09993/generation contains exact submitted scripts,selected public voice ID,returned word timings and audio URLs. qa/maze-voice-09993/segments retains source-to-clip mappings/hashes. Fifteen original WAV masters are included under audio-masters/maze-narration-09993 in this source archive; they are not Android runtime assets. prepare-audio.py downloads already-generated takes and compresses/splits them; it never calls synthesis. Generation used15 credits. manifest.json maps all runtime clips to text/duration/hash.

Build the normal release with existing Android/JDK configuration and external signing environment. No private signing material is included. app/src/main/assets/warzone/maze-voice is complete for an offline build. The external QA instrumentation source is retained only under qa; its APK is not included in this source archive or app.
''')
with (R/'design-qa.md').open('a') as f:f.write('\n\n## 0.99.93 Maze narration and punctuation\n\nfinal result: passed (observed briefing/subtitle layout scope). Exact installed screenshots in qa/maze-voice-09993/delivery-proof.jpg retain monochrome in-game presentation. Full-stop copy and Begin fit wide/compact/tablet viewports. Narration functional checks and explicit later-gameplay/audio-listening limits are in qa/maze-voice-09993/verification.md.\n')
result={'apk':str(dest),'apkBytes':dest.stat().st_size,'apkSHA256':installed['sha256'],'installedMatches':True,'normalNonDebuggableRelease':True,'testSecondsIncludingReviewAllowance':budget['usedSeconds'],'testLimitSeconds':1200,'oggClips':138,'oggBytes':audio['oggBytes'],'voicePack':str(pack),'voicePackSHA256':digest(pack),'creditsUsed':15,'creditsRemaining':574,'publication':False};(Q/'apk-package.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
