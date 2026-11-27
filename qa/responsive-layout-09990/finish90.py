from pathlib import Path
import hashlib,json,zipfile,shutil
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];QA=Path(__file__).resolve().parent
APK=ROOT/'app/build/outputs/apk/release/app-release.apk'
DEST=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.90-Responsive-Menus-Test.apk')
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
checks=json.loads((QA/'checks-final.json').read_text());assert len(checks)==3
installed=json.loads((QA/'installed-sha256.json').read_text());expected=digest(APK);assert installed['matches'] and installed['installedSHA256']==expected
budget=json.loads((QA/'test-budget.json').read_text());assert budget['usedSeconds']<=budget['limitSeconds']==3600
fallback=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.89-Menu-Fixes-Test.apk')
assert digest(fallback)=='704d76d9b35e6eab550cb85795ca254c73d8561ea2c0ea09dda2f662262a5575'
assert digest(Path('C:/timerApp/releases/Warzone-2100-Android-0.99.89-Menu-Fixes-Source.zip'))=='6d4ff7bfa52e4b59d5a941cfed3d8b807fb4f1dd4cf097b56dfc085bdd21a6e8'
with zipfile.ZipFile(fallback) as old,zipfile.ZipFile(APK) as new:
 resources=lambda z:{i.filename:(i.CRC,i.file_size) for i in z.infolist() if i.filename.startswith('res/')}
 assert resources(old)==resources(new);resourceCount=len(resources(new));assert resourceCount>0
 native=[i.filename for i in new.infolist() if i.filename.startswith('lib/') or i.filename.endswith(('.wasm','.data'))];assert native
 assert all((new.getinfo(n).CRC,new.getinfo(n).file_size)==(old.getinfo(n).CRC,old.getinfo(n).file_size) for n in native)
with zipfile.ZipFile(QA/'pre-change-source.zip') as old:
 same=[];changed=[]
 for n in old.namelist():
  if n.endswith('.java') and (ROOT/n).exists():(same if old.read(n)==(ROOT/n).read_bytes() else changed).append(n)
 assert all('app/src/main/java/com/rbabbit/blocknight/warzone/'+n in same for n in ['HomeModesView.java','HomeLayout087.java','HomeArt087.java'])
(QA/'scope-verification.json').write_text(json.dumps({'changedJavaSinceAudit':changed,'homeJavaUnchanged':True,'compiledResourceCount':resourceCount,'allCompiledResourcesUnchanged':True,'nativeAssetCount':len(native),'nativeAssetsUnchanged':True,'fallbacksSHA256Verified':True},indent=2))
if DEST.exists():assert digest(DEST)==expected,'Preserve existing release'
else:shutil.copyfile(APK,DEST)
assert digest(DEST)==expected
proof=[('Compact phone: FFA choices reflow','delivery-small-ffa.png'),('Compact phone: Maps filter fits','delivery-small-maps.png'),('Tablet: bounded Towers panels','delivery-tablet-towers.png'),('Tablet: Maze overview','delivery-tablet-maze.png'),('Tablet: Guide note contrast','delivery-tablet-guide.png'),('Tablet: Rewards / Defences','delivery-tablet-defences.png')]
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',22);sheet=Image.new('RGB',(1800,1740),'#25251f');draw=ImageDraw.Draw(sheet)
for i,(label,name) in enumerate(proof):
 x=(i%2)*900;y=(i//2)*580;draw.text((x+12,y+9),label,font=font,fill='#eee3cc');im=Image.open(QA/name).convert('RGB');im.thumbnail((876,530));sheet.paste(im,(x+(900-im.width)//2,y+43+(530-im.height)//2))
sheet.save(QA/'delivery-proof.jpg',quality=92)
note='''# Delivery verification — 0.99.90

Audit preceded all application edits: 27 PNG/XML captures across three measured emulator profiles, an issue/check list, and a retained pre-change source fallback. The audit and its overview are in this directory.

## Observed checks

- Wide/dense phone: 2400×1080 pixels, density440. Main and nested menus, difficulty changes, next/previous map selection, all four Rewards categories including Defences, existing saved-game rows, Survival/empty Saves, Campaign, Quick Game, FFA, Challenge, Maps search and keyboard dismissal, Guide scrolling, Hub matches/rankings, About/legal catalogue, Settings, disabled optional Play Games, updates result/Close, Multiplayer filter and mission list.
- Compact phone: 1280×720 pixels, density320. Main setup families/readers and optional Play Games; corrected pager corners, full Maps filter label and author/licence reached by scrolling. FFA group choices reflow into two rows rather than clipping labels. Both Maze actions remain visible.
- Tablet: 2048×1536 pixels, density240. Home, all main launcher families, Maps, Challenge, existing saves, Survival, Rewards/Defences, Guide, Hub, About and Multiplayer. Content is bounded rather than scaled into tall controls. Captures were visually reviewed, including a contact sheet.
- Final APK after the last Guide-only CSS correction: tablet Research/branch-note contrast captured and inspected; real first Maze briefing -> Begin Escort -> live HUD Convoy2× -> Return -> Home at the previously working density320. This is a launch/toggle/return check, not a completed wave or mission.
- Installed base.apk SHA256 matches the packaged delivery APK. Release build and vital lint completed. All compiled artwork records and native library/WASM/data records match 0.99.89; accepted Home source files are unchanged.

The full phone/tablet journeys took place during iteration. The last rebuild changed only shared CSS note/detail background colours; that affected Guide screen and the short native-game return were checked again on the exact delivery APK. See checks-final.json and installed-sha256.json.

## Fixture limitations and corrections

Only owned headless emulator-5562 was used, with retained data and software rendering. No saved-game deletion, app-data clear, seeded unit, purchase, account sign-in or public-room join was used. Existing Towers saves dated25Nov12:54 and16:51 remained present. Other emulator sessions and retained pilot data were not touched. The original display overrides (1080×2400/density320/free rotation0/fontScale1.0) were restored.

Initial installation failed for storage. Same-signer keep-data replacement plus a cold restart released space; expendable Android caches were trimmed. Cold-start System UI ANR dialogs were captured and recovered by closing System UI, with responsiveness checked afterward. Their underlying cause is unverified; no product fix for those fixture stalls is claimed.

An early uncompressed hierarchy assertion included covered Home content; it was corrected to inspect the active page subtree plus actual screenshots. A detail swipe initially started outside the inner scroll viewport; the corrected check reaches the full Maps author/licence. The disabled Play Games service reports “Play Games is off”, not the fixture's initially expected “Not connected”. At density440 the native briefing's accessibility bounds disagreed with its visible bounds, so that tap check was stopped and retried using the established density320 fixture. Failed stages and their captures remain recorded rather than being counted as passing checks.

test-budget.json retains the original3600-second cap and includes conservative allowances for recovery and manual visual review. These are budget allowances, not a claimed precise time breakdown. Testing stopped after the relevant checks; no extension was used.

## Unverified / out of scope

Physical phones/tablets, every OS/font-scale combination, every map/mission/full match, online joins/chat, account services/cloud operations and billing are not certified by these checks. The known dark emulator terrain is still visible in the native-game capture and remains unfixed. No engine or terrain fix is claimed.

This is a local test delivery. No VPS/feed, GitHub or Play publication was performed.
'''
(QA/'verification.md').write_text(note,encoding='utf-8')
with (ROOT/'design-qa.md').open('a',encoding='utf-8') as f:f.write('\n\n## 0.99.90 responsive menu repair\n\nAudit-first native layout refactor, approved Home/artwork retained. See `qa/responsive-layout-09990/audit.md` and `verification.md` for profiles, observed checks, fixture failures and scope limits. Exact installed APK hash verified after the final Guide contrast and Maze launch/toggle/return check. Known dark emulator terrain remains. Local test delivery only; no publication.\n')
result={'apk':str(DEST),'apkBytes':DEST.stat().st_size,'apkSHA256':expected,'installedMatches':True,'testBudgetSecondsIncludingConservativeAllowances':budget['usedSeconds'],'testLimitSeconds':3600,'publication':False};(QA/'apk-package.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
