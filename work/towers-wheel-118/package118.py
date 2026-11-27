from pathlib import Path
import copy,datetime,hashlib,json,shutil,zipfile
r=Path.cwd();q=r/'work/towers-wheel-118'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
final=[json.loads(x) for x in (q/'delivery-checks.jsonl').read_text().splitlines() if x.strip()];assert final and all(x['passed'] for x in final)
required={'Exact delivery APK installed','delivery Towers final native Save completes','delivery TDN2 final native Save completes','Crystal menu has only supported visible actions','Crystal retains its native FFA identity and no wave HUD','Delivery relevant checks complete'}
assert required<={x['name'] for x in final},required-{x['name'] for x in final}
stop=json.loads((q/'test-completed.json').read_text());budget=json.loads((q/'budget.json').read_text());extension=json.loads((q/'extension-budget.json').read_text());assert stop['completedUtc']<extension['ceilingUtc']
identity=json.loads((q/'installed-identity.json').read_text());apk_source=q/'final118.apk';assert sha(apk_source)==identity['sha256']
rows=[json.loads(x) for x in (q/'checks.jsonl').read_text().splitlines() if x.strip()];history=[x for x in rows if x['utc']>=final[0]['utc']];latest={x['name']:x for x in history};integrated=list(latest.values());assert all(x['passed'] for x in integrated)
verification=dict(version='0.99.118',exactInstalledAPK_SHA256=identity['sha256'],checks=final+integrated,integrationObservationHistory=history,testingStoppedUtc=stop['completedUtc'],budget=budget,explicitExtension=extension,stoppedWhenRelevantChecksComplete=True,fixture='Owned emulator5562 temporary userdata. Normal Greenhaven Towers, TDN2, Wave and Crystal Skirmish. No units/progression/currency/purchases seeded. Existing prepared data preserved using package uninstall -k during storage recovery. Actual Towers/Survival native saves and normal returns. Crystal Skirmish preserves disabled saving and has no Save sector. Earlier candidate full panel/service checks retained separately; its insufficient save allowance was fixed and final Save checks passed.',limits=['Catalog covers all 96 Towers maps by shared source; no 96-map playthrough or full 60-wave runs.', 'No new production/movement/steering, rewards-purchase/Satellite-effect or all-bot recertification.', 'No full saved-game reload roundtrip claimed for new saves.', 'SwiftShader fallback verified in emulator; physical hardware not newly tested.'],candidateHistory={'saveTimeout':'Successful final flush completed 489ms after previous aggregate 15s allowance; bounded Save allowance fixed to 30s and retested.', 'survivalFixture':'An unprepared TDN2 candidate run expired after waves were started early; final services checked before Skip Wave.', 'crystalFixture':'The initial checker wrongly expected constructors and Save on Crystal Skirmish. Existing native rules omit Save; its unsupported blank radial segment is now removed. Final checks preserve those restrictions.'},integrity=json.loads((q/'integrity.json').read_text()))
(q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))
base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.117-Skirmish-Campaign-UI-Source.zip');assert sha(base)=='59e3ae2f9ceec1291f83f333b27dd0f0173e98b3d6df86977604f29c5e3d1365'
names=set(json.loads((q/'changed-files.json').read_text()));names.update(['AGENTS.md','README-TOWERS-CAMPAIGN-UI-0.99.118.md','docs/qa/TOWERS-SURVIVAL-CAMPAIGN-UI-0.99.118-2026-11-27.md','docs/qa/TERRAIN-RENDERING-AND-TEST-WORKFLOW-2026-11-27.md'])
for p in q.rglob('*'):
 if p.is_file() and p.suffix in {'.py','.js','.json','.jsonl','.md','.log','.png','.xml','.txt','.zip','.patch'}:names.add(p.relative_to(r).as_posix())
for n in names:assert(r/n).is_file(),n
apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.118-Towers-Survival-Campaign-UI-Test.apk');out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.118-Towers-Survival-Campaign-UI-Source.zip');frozen=Path('C:/timerApp/releases/0.99.118-towers-survival-campaign-ui');assert not apk.exists() and not out.exists() and not frozen.exists();frozen.mkdir();shutil.copyfile(apk_source,apk);shutil.copyfile(apk_source,frozen/apk.name)
delivery=dict(version='0.99.118',apk=str(apk),apkSHA256=identity['sha256'],source=str(out),normalDemoAds=True,retainedSigningIdentity=True,exactInstalledAPK=True,testingStoppedUtc=stop['completedUtc'],publication=False)
manifest={n:sha(r/n) for n in sorted(names)}
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,entry in enumerate(entries):
  if entry.filename in names:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(entry.header_offset);clone=copy.copy(entry);clone.header_offset=new.fp.tell();left=end-entry.header_offset
  while left:
   block=raw.read(min(4*1024*1024,left));assert block;new.fp.write(block);left-=len(block)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in sorted(names):new.write(r/n,n)
 new.writestr('TOWERS-SURVIVAL-118-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2));new.writestr('TOWERS-SURVIVAL-118-DELIVERY.json',json.dumps(delivery,indent=2))
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for n,digest in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==digest,n
delivery.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True,overlayFiles=len(names));(q/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'VERIFICATION.json').write_bytes((q/'VERIFICATION.json').read_bytes());print(json.dumps(delivery,indent=2),flush=True)
