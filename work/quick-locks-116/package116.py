from pathlib import Path
import copy,datetime,hashlib,json,shutil,zipfile
r=Path.cwd();q=r/'work/quick-locks-116'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=[json.loads(x) for x in (q/'checks.jsonl').read_text().splitlines() if x.strip()]
assert rows and all(x['passed'] for x in rows)
required={'Locked level tap does not enable play', 'Completing level 1 removes the next level lock', 'Actual screenshots inspected', 'Completing level 99 removes level 100 lock', 'Completing level 90 unlocks final map level 91', 'Completed progression covers all 100 levels', 'First level unlocked, next nine locked', 'Fresh progression covers all 100 levels', 'Compact three-digit locked levels remain visible', 'Unlocked next-map state persists after return', 'Original progression restored with matching lock state', 'Exact installed APK', 'Completed final level has no lock', 'Completing map 1 unlocks level 11 without a lock'}
passed={x['name'] for x in rows};assert required<=passed,required-passed
completed=json.loads((q/'test-completed.json').read_text())['completedUtc'];budget=json.loads((q/'budget.json').read_text())
assert datetime.datetime.fromisoformat(completed)<datetime.datetime.fromisoformat(budget['ceilingUtc'])
identity=json.loads((q/'installed-identity.json').read_text());source_apk=q/'final116.apk';assert sha(source_apk)==identity['sha256']
with zipfile.ZipFile(source_apk) as new,zipfile.ZipFile('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.115-Campaign-Download-UI-Test.apk') as old:
 def assets(z):return {x.filename:(x.file_size,x.CRC) for x in z.infolist() if x.filename.startswith('assets/') and not x.filename.startswith('assets/dexopt/')}
 assert assets(new)==assets(old),'Unexpected product asset changes'
(q/'integrity.json').write_text(json.dumps({'productAssetSizesAndCRCsIdenticalTo115':True,'nativeEnginesAndMediaRetained':True,'generatedDexoptProfileExcludedBecauseJavaDexChanged':True,'normalSignatureVerifiedDuringBuild':True},indent=2))
base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.115-Campaign-Download-UI-Source.zip')
assert sha(base)=='eacedaaf888b30c96d0acdb10d350299a524cce22e03e6c19aea04f13aa7bc9a'
names=set(json.loads((q/'changed-files.json').read_text()))
names.update(['README-QUICK-GAME-LEVEL-LOCKS-0.99.116.md','docs/qa/QUICK-GAME-LEVEL-LOCKS-0.99.116-2026-11-27.md'])
for p in q.iterdir():
 if p.is_file() and p.suffix in {'.py','.js','.json','.jsonl','.md','.log','.png','.xml','.txt','.zip'}:names.add(p.relative_to(r).as_posix())
names.update((q/'probe'/name).relative_to(r).as_posix() for name in ['src/WheelProbe.java','AndroidManifest.xml','build-probe.py','quick-extension.txt'])
for name in names:assert (r/name).is_file(),name
verification={'version':'0.99.116','exactInstalledAPK_SHA256':identity['sha256'],'checks':rows,'testingStoppedUtc':completed,'budget':budget,'stoppedWhenChecksComplete':True,'fixture':'Owned emulator5562 temporary userdata. Seeded boundary progression and real completion method through external instrumentation; original progress value and key presence restored. Physical map navigation and locked tap. No full level/wave playthrough.','viewports':['2400x1080','1280x720'],'limits':['All 100 level buttons checked at fresh and completed progress; not 100 full gameplay runs.','Native engines, rewards, progress model and gameplay rules retained.'],'integrity':json.loads((q/'integrity.json').read_text())}
(q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2));names.add('work/quick-locks-116/VERIFICATION.json')
apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.116-QuickGame-Level-Locks-Test.apk');out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.116-QuickGame-Level-Locks-Source.zip');frozen=Path('C:/timerApp/releases/0.99.116-quickgame-level-locks')
assert not apk.exists() and not out.exists() and not frozen.exists(),'Preserve existing artifacts'
frozen.mkdir();shutil.copyfile(source_apk,apk);shutil.copyfile(source_apk,frozen/apk.name)
delivery={'version':'0.99.116','apk':str(apk),'apkSHA256':identity['sha256'],'source':str(out),'normalDemoAds':True,'retainedSigningIdentity':True,'exactInstalledAPK':True,'testingStoppedUtc':completed,'publication':False}
manifest={n:sha(r/n) for n in sorted(names)}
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
 new.writestr('QUICK-GAME-LOCKS-116-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2));new.writestr('QUICK-GAME-LOCKS-116-DELIVERY.json',json.dumps(delivery,indent=2))
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest,name
delivery.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True,overlayFiles=len(names))
(q/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'VERIFICATION.json').write_bytes((q/'VERIFICATION.json').read_bytes());print(json.dumps(delivery,indent=2),flush=True)
