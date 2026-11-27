from pathlib import Path
import copy,hashlib,json,shutil,zipfile
r=Path.cwd();q=r/'work/rewards-feedback-119'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
checks=[json.loads(s) for s in (q/'checks.jsonl').read_text().splitlines() if s.strip()]
assert checks and all(c['passed'] for c in checks)
required={'Acknowledgement painted before callback','Real Towers footer invokes once','Real Quick footer invokes once','All 32 catalogue images load at high resolution'}
assert required<={c['name'] for c in checks}
identity=json.loads((q/'installed-identity.json').read_text());apk_source=q/'final119.apk';assert sha(apk_source)==identity['sha256']
stop=json.loads((q/'test-completed.json').read_text())
verification=dict(version='0.99.119',exactInstalledAPK_SHA256=identity['sha256'],checks=checks,testingStoppedUtc=stop['completedUtc'],remainingUnverified=stop['remainingUnverified'],fixture='Owned emulator5562. Normal existing data; no currency/progression/units/purchases seeded. External real-Button component fixture uses a counted callback; real game launches are separate checks. Original touch-sound setting and viewport restored. Final app force-stopped.',limits=['Quick Game return confirmation not verified; first Back did not show expected dialog and no repeated launch was run.', 'No subjective speaker/headset loudness check; native stream creation and mute were observed.', 'No purchases, ad-network or broad mode/gameplay/production/movement/save regressions repeated.'],integrity=json.loads((q/'integrity.json').read_text()))
(q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))
base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.118-Towers-Survival-Campaign-UI-Source.zip')
assert sha(base)=='88c4341f4fee6827b0578a075c8f6877b37e8a7ac9d4cfdf27ec0c24d5136855'
names=set(json.loads((q/'changed-files.json').read_text()))
names.update(['AGENTS.md','README-REWARDS-FEEDBACK-0.99.119.md','docs/qa/REWARDS-ART-FOOTER-FEEDBACK-0.99.119-2026-11-27.md'])
for p in q.rglob('*'):
 if p.is_file() and '__pycache__' not in p.parts and p.suffix in {'.py','.js','.json','.jsonl','.md','.log','.png','.xml','.txt','.zip','.java','.patch'}:
  names.add(p.relative_to(r).as_posix())
for n in names:assert(r/n).is_file(),n
apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.119-Rewards-Art-Footer-Feedback-Test.apk')
out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.119-Rewards-Art-Footer-Feedback-Source.zip')
frozen=Path('C:/timerApp/releases/0.99.119-rewards-art-footer-feedback')
assert not apk.exists() and not out.exists() and not frozen.exists()
frozen.mkdir();shutil.copyfile(apk_source,apk);shutil.copyfile(apk_source,frozen/apk.name)
delivery=dict(version='0.99.119',apk=str(apk),apkSHA256=identity['sha256'],source=str(out),normalDemoAds=True,retainedSigningIdentity=True,exactInstalledAPK=True,testingStoppedUtc=stop['completedUtc'],remainingUnverified=stop['remainingUnverified'],publication=False)
manifest={n:sha(r/n) for n in sorted(names)}
print('Packaging preserved complete source with',len(names),'current overlay files',flush=True)
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,entry in enumerate(entries):
  if entry.filename in names:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(entry.header_offset);clone=copy.copy(entry);clone.header_offset=new.fp.tell();left=end-entry.header_offset
  while left:
   block=raw.read(min(4*1024*1024,left));assert block;new.fp.write(block);left-=len(block)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in sorted(names):new.write(r/n,n)
 new.writestr('REWARDS-FEEDBACK-119-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2));new.writestr('REWARDS-FEEDBACK-119-DELIVERY.json',json.dumps(delivery,indent=2))
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for n,digest in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==digest,n
delivery.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True,overlayFiles=len(names))
(q/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));(frozen/'DELIVERY.json').write_bytes((q/'DELIVERY.json').read_bytes());(frozen/'VERIFICATION.json').write_bytes((q/'VERIFICATION.json').read_bytes());print(json.dumps(delivery,indent=2),flush=True)
