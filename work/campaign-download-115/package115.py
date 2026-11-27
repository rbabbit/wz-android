from pathlib import Path
import copy,datetime,hashlib,json,shutil,zipfile
r=Path.cwd();q=r/'work/campaign-download-115'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=[json.loads(x) for x in (q/'checks.jsonl').read_text().splitlines() if x.strip()]
assert rows and all(x['passed'] for x in rows)
required={'Exact installed APK','Unconfigured preference defaults to Command Wheel','Default Command Wheel selected in real dialog','Explicit Original UI choice retained','Original choice persists on reopen','Command Wheel remains selectable','Missing videos show header instruction and disabled play','Real download shows visible percentage bytes and progress bar','Actual verified installation removes download instruction and control','Compact progress header is visible in diagnostic render','Compact ready return removes the full header','Wide ready return remains clean','Original prepared media restored and verified','Actual screenshots inspected'}
passed={x['name'] for x in rows};assert required<=passed,required-passed
completed=json.loads((q/'test-completed.json').read_text())['completedUtc'];budget=json.loads((q/'budget.json').read_text())
assert datetime.datetime.fromisoformat(completed)<datetime.datetime.fromisoformat(budget['ceilingUtc'])
identity=json.loads((q/'installed-identity.json').read_text());source_apk=q/'final115.apk';assert sha(source_apk)==identity['sha256']
with zipfile.ZipFile(source_apk) as new,zipfile.ZipFile('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.114-Campaign-Steering-HQ-Test.apk') as old:
 def assets(z):return {x.filename:(x.file_size,x.CRC) for x in z.infolist() if x.filename.startswith('assets/') and not x.filename.startswith('assets/dexopt/')}
 assert assets(new)==assets(old),'Unexpected product asset changes'
(q/'integrity.json').write_text(json.dumps({'productAssetSizesAndCRCsIdenticalTo114':True,'nativeEnginesAndMediaRetained':True,'generatedDexoptProfileExcludedBecauseJavaDexChanged':True,'normalSignatureVerifiedDuringBuild':True},indent=2))
base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.114-Campaign-Steering-HQ-Source.zip')
assert sha(base)=='6b547fac03731e3d7070a2f7efc851b7b7d0cbeb4c4a84529ba03c81fd7b3172'
names=set(json.loads((q/'changed-files.json').read_text()))
names.update(['AGENTS.md','README-CAMPAIGN-DOWNLOAD-UI-0.99.115.md','docs/qa/CAMPAIGN-DOWNLOAD-UI-0.99.115-2026-11-27.md'])
for p in q.iterdir():
 if p.is_file() and p.suffix in {'.py','.js','.json','.jsonl','.md','.log','.png','.xml','.txt','.zip'}:names.add(p.relative_to(r).as_posix())
names.update((q/'probe'/name).relative_to(r).as_posix() for name in ['src/WheelProbe.java','AndroidManifest.xml','build-probe.py','native-extension.txt'])
for name in names:assert (r/name).is_file(),name
verification={'version':'0.99.115','exactInstalledAPK_SHA256':identity['sha256'],'checks':rows,'testingStoppedUtc':completed,'budget':budget,'stoppedWhenChecksComplete':True,'fixture':'Owned emulator5562 temporary userdata; original movies atomically preserved and restored; normal pinned HTTPS archive downloaded and installed once. No seeded game progress. External native observer, physical ADB input. Network full speed restored.','viewports':['2400x1080','1280x720'],'limits':['Compact progress is a disclosed diagnostic 50% view render; the real transfer was observed wide.','Pause/resume, failures and every transient verification/installing screen were not newly certified; backend retained.','No native gameplay or multiplayer journey re-run for this Java UI/default change.'],'integrity':json.loads((q/'integrity.json').read_text())}
(q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2));names.add('work/campaign-download-115/VERIFICATION.json')
apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.115-Campaign-Download-UI-Test.apk');out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.115-Campaign-Download-UI-Source.zip');frozen=Path('C:/timerApp/releases/0.99.115-campaign-download-ui')
assert not apk.exists() and not out.exists() and not frozen.exists(),'Preserve existing artifacts'
frozen.mkdir();shutil.copyfile(source_apk,apk);shutil.copyfile(source_apk,frozen/apk.name)
delivery={'version':'0.99.115','apk':str(apk),'apkSHA256':identity['sha256'],'source':str(out),'normalDemoAds':True,'retainedSigningIdentity':True,'exactInstalledAPK':True,'testingStoppedUtc':completed,'publication':False}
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
 new.writestr('CAMPAIGN-DOWNLOAD-UI-115-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2));new.writestr('CAMPAIGN-DOWNLOAD-UI-115-DELIVERY.json',json.dumps(delivery,indent=2))
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest,name
delivery.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True,overlayFiles=len(names))
(q/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'VERIFICATION.json').write_bytes((q/'VERIFICATION.json').read_bytes());print(json.dumps(delivery,indent=2),flush=True)
