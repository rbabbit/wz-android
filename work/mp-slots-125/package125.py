from pathlib import Path
import json,datetime,copy,hashlib,zipfile,shutil,sys
R=Path.cwd();Q=R/'work/mp-slots-125'
readme='''# Multiplayer Slots control — 0.99.125

Local normal demo-ad APK, versionCode95000225. No publication or update-feed changes.

The MP waiting-room section is now named Slots. Its sole selector shows Slot1, Slot2, etc. The TA/TB team selector is removed. An in-room parchment popup replaces both native selects; it lists only the current/native-allowed positions, marks the current slot, supports direct touch scrolling and closes with Back, Escape, outside tap, close, another panel or room exit. Slot movement still uses the original native position request, host permissions and confirmed native state. Selecting the current slot does not send a request. No optimistic position/team state or native authority changes.

The decorative orange/red underline in the room plate artwork is removed from waiting-room buttons and the Quick Chat accent shadow. Existing paper/olive artwork is retained, with readable padding; browser/Home/gameplay styles are untouched.

Evidence and checks: work/mp-slots-125 contains the reproduced124 native Android picker, actual125 open/closed/compact screenshots and21 passing focused checks. The exact125 APK was installed on owned emulator5562 with the retained signer/data. A real unlisted desktop4.7 host confirmed slot movement and host-locked disabling. Typed/native Quick Chat, current-slot no-op, Back/outside/Map/QuickChat dismissal, exit cleanup and compact Ready/Leave visibility passed. Ten-slot touch scrolling used a disclosed temporary UI-only snapshot; it created no native slots or requests and was restored. An initial direct-join fixture call occurred before its invisible web profile was synchronized; the fixture was synchronized as the real native Join path already does, then the old picker was reproduced. No product networking change was made.

APK entry comparison against124 confirms only multiplayer/index.html, room-ui.js and room-ui.css changed among product assets (plus the generated baseline profile). Native engines, gameplay, frozen media, browser assets and Home source remain unchanged. No physical-phone/public-opponent gameplay test is claimed for this room-only change. Prior124 delivery and complete source remain preserved. User must test/approve this exact125 APK before any upload/feed publication.
'''
(R/'README-MULTIPLAYER-SLOTS-0.99.125.md').write_text(readme);(R/'docs/qa/MULTIPLAYER-SLOTS-0.99.125-2026-11-28.md').write_text(readme)
p=R/'AGENTS.md';p.write_text('''## MP Slots-only selector — 0.99.125

Read README-MULTIPLAYER-SLOTS-0.99.125.md. User removed TA/TB selector entirely: section is Slots with full Slot1/Slot2 labels. Do not reinstate native HTML selects/Android picker or team controls. The custom paper popup preserves allowedPositions, host locking, generation/confirmation guards, current-slot no-op and room Back cache. It closes on Back/outside/other panel/exit and scrolls directly. Room button accent stripes/underlines were removed; browser, Home and gameplay unaffected. Exact125 owned5562/private-host focused checks passed, with a disclosed UI-only ten-slot overflow snapshot restored. Local test APK/source only; no uploads/publication approval.

'''+p.read_text())
# Verify the delivery file still is the exact installed APK.
sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
apkSource=Q/'final125.apk';path=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split(':',1)[1];deviceHash=ui.adb('shell','sha256sum',path).decode().split()[0]
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(apkSource)==deviceHash
base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.124-Multiplayer-Polish-Source.zip');apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.125-Multiplayer-Slots-Test.apk');out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.125-Multiplayer-Slots-Source.zip');frozen=Path('C:/timerApp/releases/0.99.125-multiplayer-slots')
assert not apk.exists() and not out.exists() and not frozen.exists();frozen.mkdir();shutil.copyfile(apkSource,apk);shutil.copyfile(apk,frozen/apk.name)
names=set(json.loads((Q/'baseline.json').read_text())['files']);names.update(['README-MULTIPLAYER-SLOTS-0.99.125.md','docs/qa/MULTIPLAYER-SLOTS-0.99.125-2026-11-28.md']);names.update(p.relative_to(R).as_posix() for p in Q.iterdir() if p.is_file() and p.suffix in {'.py','.json','.md','.jsonl','.png'})
manifest={n:sha(R/n) for n in sorted(names)}
record={'version':'0.99.125','versionCode':95000225,'apk':str(apk),'apkSHA256':deviceHash,'source':str(out),'verification':json.loads((Q/'VERIFICATION.json').read_text()),'normalDemoAds':True,'retainedSigningIdentity':True,'publication':False,'createdUTC':datetime.datetime.now(datetime.timezone.utc).isoformat()}
print('Packaging complete matching source',flush=True)
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,entry in enumerate(entries):
  if entry.filename in names:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(entry.header_offset);clone=copy.copy(entry);clone.header_offset=new.fp.tell();left=end-entry.header_offset
  while left:
   block=raw.read(min(4*1024*1024,left));assert block;new.fp.write(block);left-=len(block)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in sorted(names):new.write(R/n,n)
 new.writestr('MP-SLOTS-125-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2));new.writestr('MP-SLOTS-125-DELIVERY.json',json.dumps(record,indent=2))
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for n,digest in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==digest,n
record.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True)
(Q/'DELIVERY.json').write_text(json.dumps(record,indent=2));(frozen/'DELIVERY.json').write_bytes((Q/'DELIVERY.json').read_bytes());print(json.dumps({k:v for k,v in record.items() if k in ['apk','source','apkSHA256','sourceSHA256','completeSourcePreserved']},indent=2))
