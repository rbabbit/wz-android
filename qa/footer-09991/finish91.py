from pathlib import Path
import json,hashlib,zipfile,shutil,math
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
wide=json.loads((Q/'checks-all.json').read_text())+json.loads((Q/'checks-tail.json').read_text())
compact=json.loads((Q/'checks-compact.json').read_text());tablet=json.loads((Q/'checks-tablet.json').read_text())
required={'campaign','campaign-saves','towers','towers-saves','rewards','survival','survival-saves','quick-game','ffa','ffa-saves','maps','challenge','challenge-saves','maze','maze-missions','guide','guide-family','hub','hub-rankings','about','about-catalogue','about-notice','play-games','multiplayer'}
assert required.issubset({v.get('screen') for v in wide})
assert len(tablet)==4 and any(v.get('expandedBackTarget') for v in compact)
assert json.loads((Q/'body-comparison.json').read_text())['bodyUnchanged']
budget=json.loads((Q/'test-budget.json').read_text());allowance='Conservative allowance for manual visual review outside scripts; not an exact duration'
if not any(s['name']==allowance for s in budget['stages']):budget['stages'].append({'name':allowance,'seconds':60})
budget['usedSeconds']=sum(s['seconds'] for s in budget['stages']);assert budget['usedSeconds']<budget['limitSeconds']==900;(Q/'test-budget.json').write_text(json.dumps(budget,indent=2))
apk=ROOT/'app/build/outputs/apk/release/app-release.apk';sha=digest(apk);installed=json.loads((Q/'installed-sha256.json').read_text());assert installed['matches'] and installed['installedSHA256']==sha
fallback=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.90-Responsive-Menus-Test.apk');assert digest(fallback)=='310603fa0f871c74dfa5d4971c46248f65fc67156caad3804733a042d1c38943'
with zipfile.ZipFile(fallback) as old,zipfile.ZipFile(apk) as new:
 before={i.filename:(i.CRC,i.file_size) for i in old.infolist() if i.filename.startswith(('assets/','lib/','res/')) and not i.filename.startswith('assets/dexopt/')};after={i.filename:(i.CRC,i.file_size) for i in new.infolist() if i.filename.startswith(('assets/','lib/','res/')) and not i.filename.startswith('assets/dexopt/')};assert before==after
dest=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.91-Footer-Test.apk');assert not dest.exists(),'Preserve releases';shutil.copyfile(apk,dest);assert digest(dest)==sha
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',20)
items=[]
for v in wide+compact+tablet:
 if v.get('screen') and v['screen'] not in [n for n,p in items]:items.append((v['screen'],Q/(v['screen']+'.png')))
atlas=Image.new('RGB',(2400,math.ceil(len(items)/2)*115),'#25251f');d=ImageDraw.Draw(atlas)
for i,(name,path) in enumerate(items):
 im=Image.open(path).convert('RGB');strip=im.crop((0,max(0,im.height-100),im.width,im.height));strip.thumbnail((1180,76));x=(i%2)*1200;y=(i//2)*115;d.text((x+10,y+3),name,font=font,fill='#eee3cc');atlas.paste(strip,(x+10,y+31))
atlas.save(Q/'footer-audit.jpg',quality=92)
proof=Image.new('RGB',(1600,1150),'#25251f');d=ImageDraw.Draw(proof)
for i,(name,label) in enumerate([('campaign','Wide phone'),('compact-campaign','Compact phone'),('tablet-campaign','Tablet'),('guide-family','Nested Guide page')]):
 im=Image.open(Q/(name+'.png')).convert('RGB');im.thumbnail((780,515));x=(i%2)*800;y=(i//2)*575;d.text((x+10,y+8),label,font=font,fill='#eee3cc');proof.paste(im,(x+(800-im.width)//2,y+40+(515-im.height)//2))
proof.save(Q/'delivery-proof.jpg',quality=92)
note='''# Footer0.99.91 — verification

Audited the installed0.99.90 Campaign and approved mock before edits; retained source snapshots and existing full fallback APK/source. Only WarTableScene.java and the application version changed in production files. All assets, native libraries and compiled artwork entries match0.99.90.

Actual2400×1080/density320 checks covered Campaign and saves; Towers/saves/Rewards including Defences; Survival and saves; Quick Game; FFA/saves/Maps and keyboard return; Challenge and saves; Maze/mission list; Guide/research family and history Back; Hub/rankings; About/catalogue/notices; optional Play Games; Multiplayer. Settings/update dialogs retain their current controls and were opened/closed. Footer taps returned through the existing parent/history routes to Home. Home's current navigation footer remains unchanged.

Actual1280×720/density320 and2048×1536/density240 spot checks covered Campaign, Towers, Guide and Multiplayer. Footer bounds/centre alignment were checked in each capture and visually reviewed. The compact Campaign Back action also worked from the expanded touch area above its small visible face. A pixel comparison of Campaign before/after found no changes above the existing56-pixel rail at density320.

The initial notices test expected a heading that is not rendered in that document reader; it stopped there. The expectation was corrected to the actual visible licence body, and the document/Back plus remaining utility/Multiplayer checks were completed without repeating earlier pages. A pre-existing cold-boot System UI stall was captured and recovered using the bounded install helper. Neither fixture event is counted as a passing app check. See JSON results and failure capture.

The installed APK SHA256 matches the packaged APK. Release build/vital lint passed. All testing used owned headless emulator5562 with retained app data; no physical device or other emulator session was operated, and no save deletion, seeded fixtures, purchase, account sign-in or public-room join occurred. Display overrides were restored to1080×2400/density320/free rotation0. Gameplay/engines were unchanged and were not retested for this footer-only change.

test-budget.json retains the900-second limit and includes a conservative60-second visual-review allowance, not a claimed precise timing breakdown. Physical devices, other OS/font-scale combinations and gameplay are outside these footer checks. No publication or feed changes were performed.
'''
(Q/'verification.md').write_text(note,encoding='utf-8')
with (ROOT/'design-qa.md').open('a',encoding='utf-8') as f:f.write('\n\n## 0.99.91 compact footer\n\nApproved Back plus centred Strategy by Design added to shared subpage rail without changing its height or content bounds. All menu/nested footer routes and compact/tablet spot checks recorded in `qa/footer-09991/verification.md`. Exact installed APK hash verified, local test delivery only.\n')
result={'apk':str(dest),'apkBytes':dest.stat().st_size,'apkSHA256':sha,'installedMatches':True,'checkedWideStates':len({v['screen'] for v in wide}),'testSecondsIncludingVisualAllowance':budget['usedSeconds'],'testLimitSeconds':900,'assetsLibsArtworkUnchanged':True,'publication':False};(Q/'apk-package.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
