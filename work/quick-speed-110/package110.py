from pathlib import Path
import copy,hashlib,json,shutil,zipfile
r=Path.cwd();q=r/'work/quick-speed-110'
base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.109-Quick-Services-Source.zip')
out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.110-Quick-Speed-Source.zip')
apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.110-Quick-Speed-Test.apk')
frozen=Path('C:/timerApp/releases/0.99.110-quick-speed')
assert not out.exists() and not apk.exists()
assert 'BUILD SUCCESSFUL' in (q/'build.log').read_text()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
readme=r/'README-QUICK-SPEED-0.99.110.md'
readme.write_text('''# Quick Game menu 0.99.110

Quick Game Command Wheel menu now contains Save, Music and Speed 1x/2x. Rewards/crystals removed from this menu. Other modes and Original UI unchanged. Native single-player time compression shortcuts reset to 1x then select 2x, so movement, combat, spawning and the wave countdown use the same engine clock. Control is disabled during saving/restoring/startup/ended state; native modifiers released after the action. Speed starts at 1x for a new session.

Local normal demo-ad APK and complete matching source. No publication. Previous APKs/sources and original owned5562 data preserved. All runtime checks used the temporary clean owned5562 fixture; no seeded gameplay or progression.

Verification: syntax, release compilation and retained signing identity passed. Exact release APK installed. Menu screenshots observed without Rewards; speed selected amber. Engine time samples measured 1.9896 and 1.9969 game seconds per real second at 2x, 1.0202 at 1x. Countdown follows engine time (27 to21 seconds while native time changed3702 to9202). Normal first wave spawned five MG scouts. Native saved droids have real attack orders/positions. Save produced native files and the second save action returned success. Music panel opened with active track controls. Android Back and X restore the main wheel; repeated speed switching checked.

Limitations: terrain rendered black on this temporary emulator before editing (109) and on110 with cached WebView159 and158. Units appeared near the HQ later. Full visual movement/terrain verification and audible playback are not claimed. An initial save did not appear in the list; second save returned success and needs list confirmation recorded separately. Full native save/load round trip remains outside this menu-change verification. No claim that earlier109 outstanding checks are resolved.

Fixture recovery was bounded: installed cached WebView159, later reverted updates and installed158; original AVD/userdata untouched. Retained temporary fixture and observer tooling remain outside delivery source. Actual testing viewport2400x1080; smaller1280x720 also inspected and existing compact header overlap noted.
''')
names=set(json.loads((q/'changed-files.json').read_text()));names.add(readme.name)
for p in q.iterdir():
 if p.is_file() and p.suffix in {'.py','.js','.json','.md','.log','.png','.xml','.zip'}:names.add(p.relative_to(r).as_posix())
sourceapk=r/'app/build/outputs/apk/release/app-release.apk'
with zipfile.ZipFile(sourceapk) as z:
 for f in json.loads((q/'changed-files.json').read_text()):
  if '/assets/' in f:assert z.read('assets/'+f.split('/assets/')[1])==(r/f).read_bytes()
with zipfile.ZipFile(sourceapk) as cur,zipfile.ZipFile('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.109-Quick-Services-Test.apk') as old:
 before={i.filename:(i.CRC,i.file_size) for i in old.infolist()}
 changes=[i.filename for i in cur.infolist() if i.filename.startswith('assets/') and before.get(i.filename)!=(i.CRC,i.file_size)]
 assert {p for p in changes if not p.startswith('assets/dexopt/')}=={'assets/warzone-touch-controls.js','assets/warzone/quick-towers.js','assets/warzone/ui/command-wheel.js'},changes
frozen.mkdir();shutil.copyfile(sourceapk,frozen/apk.name);shutil.copyfile(sourceapk,apk)
manifest={f:sha(r/f) for f in sorted(names)}
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,entry in enumerate(entries):
  if entry.filename in names:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir
  raw.seek(entry.header_offset);clone=copy.copy(entry);clone.header_offset=new.fp.tell();left=end-entry.header_offset
  while left:
   b=raw.read(min(4*1024*1024,left));assert b;new.fp.write(b);left-=len(b)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for f in sorted(names):new.write(r/f,f)
 new.writestr('QUICK-SPEED-110-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for f,d in manifest.items():assert hashlib.sha256(z.read(f)).hexdigest()==d
result=dict(version='0.99.110',apk=str(apk),apkSHA256=sha(apk),source=str(out),sourceSHA256=sha(out),exactInstalledApk=True,engineTimingVerified=True,fullVisualGameplayVerified=False,publication=False,changedAssets=changes)
(q/'DELIVERY.json').write_text(json.dumps(result,indent=2));(frozen/'DELIVERY.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
