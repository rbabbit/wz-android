from pathlib import Path
import json,datetime,hashlib,copy,zipfile,shutil

r=Path.cwd();q=r/'work/campaign-controls-113'
rows=[json.loads(l) for l in (q/'checks.jsonl').read_text().splitlines() if l.strip()]
assert rows and all(x['passed'] for x in rows)
passed={x['name'] for x in rows}
required={'Exact installed APK','All Combat ON before regression','Wide Build reopening 1','Wide Build reopening 2','Wide Build reopening 3','All Combat native selection restored after Build','Research after Build succeeds','Manufacturing after Build succeeds','Compact Build opening','Compact Build reopening','Main wheel input restored','Wide screenshots visually inspected','Compact screenshots visually inspected'}
required.update(size+' '+kind for size in ['wide','compact'] for kind in ['native HQ thumbnail','selected generator readable','native constructors retained'])
assert required<=passed,required-passed
budget=json.loads((q/'budget.json').read_text());completed=json.loads((q/'test-completed.json').read_text())['completedUtc'];assert datetime.datetime.fromisoformat(completed)<datetime.datetime.fromisoformat(budget['ceilingUtc'])
identity=json.loads((q/'installed-identity.json').read_text())
verification={'scope':'Reproduced and repaired Build reopen failure, selected-row contrast and Project HQ native artwork','startedUtc':budget['startedUtc'],'completedUtc':completed,'withinOneHourCeiling':True,'stoppedWhenChecksComplete':True,'exactInstalledAPK_SHA256':identity['sha256'],'passedChecks':sorted(passed),'reproduction':json.loads((q/'BUILD-ERROR-CAUSE.json').read_text()),'fixture':'Owned emulator5562 temporary userdata; retained normal Campaign checkpoint; no seeded units, buildings or progress','viewports':['2400x1080','1280x720'],'nativeEvidence':'Three constructor IDs retained during Build; All Combat native selectedIds restored to commandableIds after close','limits':['No full mission or long production suite required or run.','Original UI visual journey and other mode gameplay were not newly tested; original shared toggle semantics retained.'],'artProvenance':json.loads((q/'hq-art-provenance.json').read_text())}
(q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.112-Panel-Cleanup-Source.zip');assert sha(base)=='414fc20903d83378614af1cbadf73d62110fad0c1a702af1b661afa3bfb9efa6'
source_apk=q/'final113.apk';assert sha(source_apk)==identity['sha256'];assert 'BUILD SUCCESSFUL' in (q/'build.log').read_text()
names=set(json.loads((q/'changed-files.json').read_text()));names.update(['AGENTS.md','README-CAMPAIGN-CONTROLS-0.99.113.md','qa/v5.5/stock-build-menu.png'])
for p in q.iterdir():
 if p.is_file() and p.suffix.lower() in {'.py','.js','.json','.jsonl','.md','.log','.png','.xml','.zip'}:names.add(p.relative_to(r).as_posix())
for n in names:assert (r/n).is_file() and (r/n).suffix.lower() not in {'.apk','.img','.qcow2','.jks','.keystore','.key','.pem','.class'},n
with zipfile.ZipFile(source_apk) as z:
 for n in names:
  if '/assets/' in n:assert z.read('assets/'+n.split('/assets/')[1])==(r/n).read_bytes(),n
out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.113-Campaign-Build-Fixes-Source.zip');apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.113-Campaign-Build-Fixes-Test.apk');frozen=Path('C:/timerApp/releases/0.99.113-campaign-build-fixes')
assert not out.exists() and not apk.exists() and not frozen.exists(),'Preserve prior deliveries'
frozen.mkdir();shutil.copyfile(source_apk,apk);shutil.copyfile(source_apk,frozen/apk.name);assert sha(apk)==identity['sha256']
delivery={'version':'0.99.113','apk':str(apk),'apkSHA256':identity['sha256'],'source':str(out),'normalDemoAds':True,'retainedSigningIdentity':True,'exactInstalledAPK':True,'verificationScope':verification['scope'],'testsWithinCeiling':True,'testingStoppedUtc':completed,'publication':False}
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
 new.writestr('CAMPAIGN-CONTROLS-113-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2));new.writestr('CAMPAIGN-CONTROLS-113-DELIVERY.json',json.dumps(delivery,indent=2))
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest,name
 assert z.read('qa/v5.5/stock-build-menu.png')==(r/'qa/v5.5/stock-build-menu.png').read_bytes()
delivery.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True,overlayFiles=len(names))
(q/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'VERIFICATION.json').write_bytes((q/'VERIFICATION.json').read_bytes());print(json.dumps(delivery,indent=2),flush=True)
