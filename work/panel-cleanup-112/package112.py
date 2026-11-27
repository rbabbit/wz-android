from pathlib import Path
import json,datetime,hashlib,copy,zipfile,shutil

r=Path.cwd();q=r/'work/panel-cleanup-112'
rows=[json.loads(l) for l in (q/'checks.jsonl').read_text().splitlines() if l.strip()]
assert rows and all(x['passed'] for x in rows),'Resolve recorded failures before delivery'
passed={x['name'] for x in rows}
required={'Exact installed APK','Nine-panel shared code unchanged from verified candidate','Main wheel Menu retained','Quick wide chevron is above picker content','Quick compact chevron is above picker content','Quick wide picker chevron restores wheel input','Quick compact picker chevron restores wheel input','quick-build-picker-wide discreet chevron','quick-build-picker-compact discreet chevron','Final Research chevron closes and restores input','Final Help chevron closes and restores input','Final integrated wheel input restored','Quick wide picker contents visibly rendered','Quick compact picker contents visibly rendered','Accepted visible compact picker closes physically'}
required.update(n+' discreet borderless chevron' for n in ['final-research','final-help'])
assert required<=passed,required-passed
candidate=[json.loads(l) for l in (q/'checks-shared-candidate.jsonl').read_text().splitlines() if l.strip()]
candidate_passed={x['name'] for x in candidate if x['passed'] and not x['name'].startswith('quick-build-picker')}
candidate_required={'Main Menu Back restores commands','Repeated close and reopen restores wheel input','Designer native return to Manufacturing preserved','Blueprints native return to Manufacturing preserved','Compact main commands usable after panels','Shared menu chevron restores wheel input','maze-game-menu discreet chevron'}
candidate_required.update(n+' discreet borderless chevron' for n in ['wide-research','wide-build','wide-factory','wide-queue','wide-players','wide-help','wide-design','wide-blueprints','wide-intelligence','compact-research','compact-help'])
assert candidate_required<=candidate_passed,candidate_required-candidate_passed
budget=json.loads((q/'budget.json').read_text());end=datetime.datetime.now(datetime.timezone.utc)
assert end<datetime.datetime.fromisoformat(budget['ceilingUtc'])
identity=json.loads((q/'installed-identity.json').read_text())
verification={'scope':'Shared Command Wheel panel headers: parent shortcut removal, discreet chevron, native close/navigation and compact layout','startedUtc':budget['startedUtc'],'completedUtc':end.isoformat(),'withinCeiling':True,'passedChecks':sorted(passed),'exactInstalledAPK_SHA256':identity['sha256'],'fixture':'Owned emulator5562 temporary userdata; retained normal Campaign checkpoint, no seeded progression or units','viewports':['2400x1080','1280x720'],'coverage':'Nine Campaign panel states, factory navigation, compact layouts and Maze shared-menu close exercised before the final Quick-only z-index correction. Final APK: exact installed hash, byte-identical shared panel JS/styles except the Quick-only stacking fix, Quick picker wide/compact hit testing and physical close, then an integrated Campaign Research/Menu/Help return path.','earlierSharedCandidate':json.loads((q/'shared-candidate-identity.json').read_text()),'earlierSharedPassingChecks':sorted(candidate_passed),'resolvedQuickPickerFinding':json.loads((q/'quick-picker-finding.json').read_text()),'fixtureLessons':json.loads((q/'fixture-correction.json').read_text()),'limits':['No complete missions, production suites or exhaustive mode-by-mode gameplay run; this change affects shared panel chrome.','Original UI retains its existing controls; wheel centre controls retain their approved design.']}
(q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.111-Campaign-Menu-Source.zip')
assert sha(base)=='5b3d18f410fad48a319b33dfee3ed93dab7f4f56d9f169143eb7ece549e8c1d8'
source_apk=q/'final112.apk';assert sha(source_apk)==identity['sha256']
assert 'BUILD SUCCESSFUL' in (q/'build.log').read_text()
names=set(json.loads((q/'changed-files.json').read_text()))
names.update(['AGENTS.md','README-PANEL-CLEANUP-0.99.112.md'])
for p in q.iterdir():
 if p.is_file() and p.suffix.lower() in {'.py','.js','.json','.jsonl','.md','.log','.png','.xml','.zip'}:names.add(p.relative_to(r).as_posix())
for n in names:assert (r/n).is_file() and (r/n).suffix.lower() not in {'.apk','.img','.qcow2','.jks','.keystore','.key','.pem','.class'},n
with zipfile.ZipFile(source_apk) as z:
 for n in names:
  if '/assets/' in n:assert z.read('assets/'+n.split('/assets/')[1])==(r/n).read_bytes(),n

out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.112-Panel-Cleanup-Source.zip')
apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.112-Panel-Cleanup-Test.apk')
frozen=Path('C:/timerApp/releases/0.99.112-panel-cleanup')
assert not out.exists() and not apk.exists() and not frozen.exists(),'Preserve earlier deliveries'
frozen.mkdir();shutil.copyfile(source_apk,apk);shutil.copyfile(source_apk,frozen/apk.name)
assert sha(apk)==identity['sha256']
delivery={'version':'0.99.112','apk':str(apk),'apkSHA256':identity['sha256'],'source':str(out),'normalDemoAds':True,'retainedSigningIdentity':True,'exactInstalledAPK':True,'runtimeVerifiedScope':verification['scope'],'publication':False}
manifest={n:sha(r/n) for n in sorted(names)}
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,entry in enumerate(entries):
  if entry.filename in names:continue
  end_offset=entries[i+1].header_offset if i+1<len(entries) else old.start_dir
  raw.seek(entry.header_offset);clone=copy.copy(entry);clone.header_offset=new.fp.tell();left=end_offset-entry.header_offset
  while left:
   block=raw.read(min(4*1024*1024,left));assert block;new.fp.write(block);left-=len(block)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for name in sorted(names):new.write(r/name,name)
 new.writestr('PANEL-CLEANUP-112-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
 new.writestr('PANEL-CLEANUP-112-DELIVERY.json',json.dumps(delivery,indent=2))
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest,name
delivery.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True,overlayFiles=len(names),verificationCompletedUtc=verification['completedUtc'])
(q/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'VERIFICATION.json').write_bytes((q/'VERIFICATION.json').read_bytes())
print(json.dumps(delivery,indent=2),flush=True)
