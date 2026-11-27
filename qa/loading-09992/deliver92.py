from pathlib import Path
import json,hashlib,shutil,zipfile
from PIL import Image,ImageDraw,ImageFont
R=Path.cwd();Q=R/'qa/loading-09992';apk=R/'app/build/outputs/apk/release/app-release.apk'
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
installed=json.loads((Q/'installed.json').read_text());assert installed['matches'] and digest(apk)==installed['sha256']
fallback=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.91-Footer-Test.apk');assert digest(fallback)=='fe631f17b9a3dd5b7316f7c92156b3c04c3799209f6da0cdfa4ebb425e9de0fa'
with zipfile.ZipFile(fallback) as old,zipfile.ZipFile(apk) as new:
 changed=[]
 for e in old.infolist():
  if e.filename.startswith(('assets/','lib/','res/')) and not e.filename.startswith('assets/dexopt/'):
   now=new.getinfo(e.filename)
   if (now.CRC,now.file_size)!=(e.CRC,e.file_size):changed.append(e.filename)
 added=[e.filename for e in new.infolist() if e.filename.startswith(('assets/','lib/','res/')) and e.filename not in old.namelist()]
 assert set(changed)<={'assets/multiplayer/multiplayer.css','assets/multiplayer/index.html'},changed
 assert added==['assets/warzone/ui/wt-loading-092.png'],added
 result={'changedBundledAssets':changed,'addedBundledAssets':added,'nativeLibrariesAndExistingGameDataUnchanged':True};(Q/'asset-comparison.json').write_text(json.dumps(result,indent=2))
budget=json.loads((Q/'budget.json').read_text());assert budget['usedSeconds']<900
out=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.92-Loading-InGame-Test.apk');assert not out.exists();shutil.copyfile(apk,out);assert digest(out)==installed['sha256']
result={'apk':str(out),'apkSHA256':installed['sha256'],'apkBytes':out.stat().st_size,'installedMatches':True,'normalNonDebuggableRelease':True,'sameLocalTestCertificate':True,'testSecondsIncludingVisualAllowance':budget['usedSeconds'],'testLimitSeconds':900,'publication':False};(Q/'apk-package.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
proof=Image.new('RGB',(1600,1560),'#28281f');d=ImageDraw.Draw(proof);font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',19)
for i,(file,label) in enumerate([('approved-loading-mock.png','Approved mock'),('towers-loading.png','Exact APK: live loading'),('before-return.png','Before: sepia in-game Return'),('maze-return.png','Exact APK: monochrome Return'),('compact-loading.png','Exact APK: compact 1280 x 720'),('tablet-loading.png','Exact APK: tablet 2048 x 1536')]):
 im=Image.open(Q/file).convert('RGB');im.thumbnail((780,475));x=(i%2)*800;y=(i//2)*520;d.text((x+10,y+7),label,font=font,fill='#eee2bf');proof.paste(im,(x+(800-im.width)//2,y+38+(475-im.height)//2))
proof.save(Q/'delivery-proof.jpg',quality=92)
note='''# 0.99.92 loading and in-game presentation verification

The exact non-debuggable release APK was installed in owned headless emulator5562. Installed SHA256 matches delivery. Existing .91 APK/source and app data were preserved. Same local test signing certificate (4499efe00477c7c724c06a1dd96f935864548665c13ab5e2bd0a9c0f83f7cb15), not a publication.

Observed on exact APK: Maze briefing/Begin Escort, live HUD, monochrome Return, Cancel with Build input, repeated Return and restored Maze menu; Towers live HUD, monochrome Rewards drawer, Return and menu; Quick Game and FFA loading, live controls, Return and parent menus. Survival loaded on the tablet, live HUD/control layout captured, Android Back first closed an in-game state, second Back opened the monochrome Return confirmation, then returned to Survival. No purchases or save overwrites. No seeded game states used.

Actual 2400x1080/density320, compact1280x720/density320, tablet2048x1536/density240 viewports were captured. Compact/tablet checks focused on actual loading layout; Survival also reached gameplay on tablet. Artwork scales uniformly inside a full-screen matching olive desk instead of being stretched or cropped. No loading-screen controls or text clip in captures. Dynamic native status and indeterminate animation replace the mock's painted status/progress; this is activity, not a fabricated percentage.

Visual comparison: approved mock, APK loading and before/after Return appear together in delivery-proof.jpg. Static artwork composition, tank, logo, map, typography and palette are retained. Responsive added desk space and live stage text are intentional. Original engine art stays coloured; gameplay HUD is unchanged.

Coverage limits: Campaign and legacy Duel route through the same native loading class but were not separately launched. Challenge also uses that class; not separately launched. Multiplayer's existing joining/loading cover uses the same artwork with live title/detail and Cancel preserved; its native leave dialog now uses monochrome controls. No public room was joined/hosted, so multiplayer loading/leave presentation is source-reviewed, not claimed runtime-verified. Engine-failure and music-continuation text expansion is source-reviewed, not fault-injected. Result/replay overlays use monochrome constants but no victory/defeat was forced. The Rewards drawer was inspected visually; category purchasing/equipment behaviour was outside these presentation checks.

Fixture events: initial install required the retained-data replacement because normal update lacked temporary storage. Cold boot produced the known System UI ANR, captured and closed once. One draft APK was installed before a multiline loading-text fallback refinement; the final APK was then rebuilt/reinstalled and its exact hash checked before delivery tests. Maze test expectations were corrected for its briefing appearing after native startup. A Towers expectation matched the bootstrap Wave label too early; corrected to actual gameplay controls before continuing. Neither fixture mismatch was treated as a product defect or counted as a passing journey. Existing very dark emulator terrain remains outside this change; engine/native/game data are unchanged.

Testing recorded 856.814 seconds including a conservative60-second visual-review allowance, below900 seconds. Original overrides restored:1080x2400,density320,free rotation0. No other emulator/physical device operated, no app-data clear, no publication/feed changes. Build and vital lint passed. Existing compiled art, native libraries and gameplay data entries match .91; only multiplayer presentation CSS plus the new loading PNG changed among bundled game assets.
'''
(Q/'verification.md').write_text(note)
(R/'README-LOADING-0.99.92.md').write_text('''# Warzone2100 Android0.99.92 — loading and in-game presentation test

Approved war-table loading artwork is now shared by all native game loading paths, with live status and indeterminate activity. Multiplayer joining/loading uses the same artwork while retaining connection text and Cancel. In-game Return/leave dialogs and Rewards drawer/popup controls use an independent original monochrome theme; frontend menu styling is preserved. Long error/music prompts retain an expanded readable native surface and existing click actions.

Normal local test APK and complete matching source only. No publication authorized. See qa/loading-09992/verification.md for observed checks and explicit coverage limits. Tested exact delivery APK on owned5562 within15 minutes including audit/install/recovery and a visual-review allowance. Campaign/Challenge/legacy Duel and live multiplayer were not individually launch-tested; shared source paths were reviewed.

New native class: WarTableLoadingView. New InGameTheme and InGameControlDrawable retain the original monochrome theme independent of TowersTheme. Production raster: app/src/main/assets/warzone/ui/wt-loading-092.png, prepared using built-in imagegen from the approved mock; prompt and provenance are in qa/loading-09992/asset.md. QA captures, scripts, original-source snapshots, timing and installed/delivery hashes are included. Keep .91 fallbacks, saves and prepared states.
''')
with (R/'design-qa.md').open('a') as f:f.write('\n\n## 0.99.92 loading and in-game chrome\n\nfinal result: passed (observed visual presentation scope). Approved mock and exact APK compared in qa/loading-09992/delivery-proof.jpg. War-table loading artwork retained, live status/activity; uniform scaling across wide/compact/tablet. Monochrome in-game Return and Rewards drawer inspected. Five mode journeys reached gameplay; coverage limits and fixture corrections explicitly recorded in qa/loading-09992/verification.md. No claim of exhaustive Campaign/Challenge/Duel/live-multiplayer or terminal-result testing.\n')
