from pathlib import Path
import copy,datetime,hashlib,json,shutil,zipfile
r=Path.cwd();q=r/'work/skirmish-wheel-117'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=[json.loads(x) for x in (q/'checks.jsonl').read_text().splitlines() if x.strip()]
assert rows and all(x['passed'] for x in rows)
required={'challenge compact menu shares footprint', 'challengeSetup restored through Android Back return', 'ffa Campaign main wheel and clean header', 'maps-help discreet borderless chevron', 'ffa players opens through menu', 'challenge native Save finishes and resumes', 'maps input restored after menu services', 'challenge-research discreet borderless chevron', 'ffa supported mode services retained', 'maps queue opens through menu', 'maps native frame and map ready', 'challenge same-position menu wheel', 'Campaign Build still opens', 'Challenge retains its own bot and mode rules', 'challenge-players discreet borderless chevron', 'maps same-position menu wheel', 'challenge input restored after menu services', 'ffa-research discreet borderless chevron', 'challenge-factory discreet borderless chevron', 'ffa direct Build-close-Build', 'maps direct Build-close-Build', 'maps-players discreet borderless chevron', 'Campaign normal return preserves Home input', 'maps compact menu shares footprint', 'ffa Android Back restores normal wheel', 'maps supported mode services retained', 'maps-factory discreet borderless chevron', 'challenge players opens through menu', 'maps-queue discreet borderless chevron', 'challenge direct Build-close-Build', 'Campaign five-item menu and footprint preserved', 'ffaSetup restored through Android Back return', 'maps Campaign main wheel and clean header', 'All three software-renderer configs verified', 'ffa input restored after menu services', 'ffa-factory discreet borderless chevron', 'challenge queue opens through menu', 'maps-build discreet borderless chevron', 'challenge-help discreet borderless chevron', 'ffa same-position menu wheel', 'Actual screenshots inspected', 'challenge supported mode services retained', 'maps factory opens through native controls', 'Downloaded Maps launch uses selected map', 'maps Music menu opens', 'challenge factory opens through native controls', 'maps-research discreet borderless chevron', 'maps Build opens', 'maps players opens through menu', 'ffa-help discreet borderless chevron', 'Campaign shared main wheel preserved', 'Exact installed APK', 'ffa queue opens through menu', 'maps research opens through native controls', 'ffa-build discreet borderless chevron', 'ffa factory opens through native controls', 'challenge research opens through native controls', 'mapsSetup restored through Android Back return', 'ffa-players discreet borderless chevron', 'challenge native frame and map ready', 'challenge menu close restores normal wheel', 'challenge-build discreet borderless chevron', 'maps native Save finishes and resumes', 'Maps temporary daily access restored', 'ffa native Save finishes and resumes', 'maps Android Back restores normal wheel', 'ffa Build opens', 'challenge Music menu opens', 'challenge Campaign main wheel and clean header', 'ffa menu close restores normal wheel', 'ffa Music menu opens', 'challenge Android Back restores normal wheel', 'Campaign menu return preserved', 'challenge Build opens', 'ffa native frame and map ready', 'ffa compact menu shares footprint', 'ffa research opens through native controls', 'maps menu close restores normal wheel', 'challenge-queue discreet borderless chevron', 'ffa-queue discreet borderless chevron'}
passed={x['name'] for x in rows};assert required<=passed,required-passed
completed=json.loads((q/'test-completed.json').read_text())['completedUtc'];budget=json.loads((q/'budget.json').read_text())
assert datetime.datetime.fromisoformat(completed)<datetime.datetime.fromisoformat(budget['ceilingUtc'])
identity=json.loads((q/'installed-identity.json').read_text());source_apk=q/'final117.apk';assert sha(source_apk)==identity['sha256']
with zipfile.ZipFile(source_apk) as new,zipfile.ZipFile('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.116-QuickGame-Level-Locks-Test.apk') as old:
 def assets(z):return {x.filename:(x.file_size,x.CRC) for x in z.infolist() if x.filename.startswith('assets/') and not x.filename.startswith('assets/dexopt/')}
 a,b=assets(new),assets(old);changed={n for n in a.keys()|b.keys() if a.get(n)!=b.get(n)};expected={'assets/warzone/ui/command-wheel.js','assets/warzone/ui/command-wheel.css','assets/warzone/index-ffa.html','assets/warzone/index-challenge.html'};assert changed==expected,changed
(q/'integrity.json').write_text(json.dumps({'onlyFourExpectedUIAndLauncherAssetsChanged':True,'nativeEnginesAndMediaRetained':True,'generatedDexoptProfileExcludedBecauseJavaDexChanged':True,'normalSignatureVerifiedDuringBuild':True},indent=2))
base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.116-QuickGame-Level-Locks-Source.zip')
assert sha(base)=='2aa472e08ff129cccec0ff3b9b399f80100ac8755b418a66de7d63bfcfe3935e'
names=set(json.loads((q/'changed-files.json').read_text()))
names.update(['AGENTS.md','README-SKIRMISH-CAMPAIGN-UI-0.99.117.md','docs/qa/SKIRMISH-CAMPAIGN-UI-0.99.117-2026-11-27.md','docs/qa/TERRAIN-RENDERING-AND-TEST-WORKFLOW-2026-11-27.md'])
for p in q.iterdir():
 if p.is_file() and p.suffix in {'.py','.js','.json','.jsonl','.md','.log','.png','.xml','.txt','.zip','.patch'}:names.add(p.relative_to(r).as_posix())
names.update((q/'probe'/name).relative_to(r).as_posix() for name in ['src/WheelProbe.java','AndroidManifest.xml','build-probe.py','route-extension.txt'])
for name in names:assert (r/name).is_file(),name
verification={'version':'0.99.117','exactInstalledAPK_SHA256':identity['sha256'],'checks':rows,'testingStoppedUtc':completed,'budget':budget,'stoppedWhenChecksComplete':True,'fixture':'Owned emulator5562 temporary userdata. Normal FFA EMAG, actual downloaded a_maze and Challenge firefight. No units/buildings/research seeded. One isolated Maps daily-access grant preserved/restored, no currency/purchase changes. Three native saves retained. Campaign original Alpha checkpoint used for regression.','viewports':['2400x1080','1280x720'],'limits':['No full missions, all-map/bot suite, production/movement/steering or purchase-flow re-certification.','No full save-load roundtrip claimed for the new three skirmish saves.','SwiftShader fallback verified in emulator; physical hardware graphics not newly tested.'],'integrity':json.loads((q/'integrity.json').read_text())}
(q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2));names.add('work/skirmish-wheel-117/VERIFICATION.json')
apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.117-Skirmish-Campaign-UI-Test.apk');out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.117-Skirmish-Campaign-UI-Source.zip');frozen=Path('C:/timerApp/releases/0.99.117-skirmish-campaign-ui')
assert not apk.exists() and not out.exists() and not frozen.exists(),'Preserve existing artifacts'
frozen.mkdir();shutil.copyfile(source_apk,apk);shutil.copyfile(source_apk,frozen/apk.name)
delivery={'version':'0.99.117','apk':str(apk),'apkSHA256':identity['sha256'],'source':str(out),'normalDemoAds':True,'retainedSigningIdentity':True,'exactInstalledAPK':True,'testingStoppedUtc':completed,'publication':False}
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
 new.writestr('SKIRMISH-CAMPAIGN-UI-117-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2));new.writestr('SKIRMISH-CAMPAIGN-UI-117-DELIVERY.json',json.dumps(delivery,indent=2))
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest,name
delivery.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True,overlayFiles=len(names))
(q/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'VERIFICATION.json').write_bytes((q/'VERIFICATION.json').read_bytes());print(json.dumps(delivery,indent=2),flush=True)
