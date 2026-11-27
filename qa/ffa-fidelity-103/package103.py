from pathlib import Path
import copy,hashlib,json,zipfile,shutil
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
B=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.102-Compact-FFA-Source.zip')
O=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.103-FFA-Fidelity-Source.zip')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 assert not O.exists(),'Preserve existing source deliveries'
 info=json.loads((Q/'candidate-final.json').read_text());installed=json.loads((Q/'installed-full.json').read_text());runtime=json.loads((Q/'runtime-complete.json').read_text());apk=Path(info['apk'])
 assert sha(apk)==info['sha256']==installed['sha256'] and runtime['exactDeliveryApkVerified']
 assert 'final result: passed' in (R/'design-qa.md').read_text(encoding='utf-8')
 names={'README-FFA-FIDELITY-0.99.103.md','app/build.gradle.kts','design-qa.md'}
 with zipfile.ZipFile(B) as old:
  oldnames=set(old.namelist());changed=[]
  for p in (R/'app/src/main/java').rglob('*.java'):
   n=p.relative_to(R).as_posix()
   if n not in oldnames or old.read(n)!=p.read_bytes():names.add(n);changed.append(n)
 assert changed==['app/src/main/java/com/rbabbit/blocknight/warzone/FfaSetupView.java'],changed
 for n in ['VERIFICATION.md','checklist.md','installed-full.json','full-menu-checks.json','runtime-complete.json','candidate-final.json','budget-resume.json','build-final.log','package103.py','ui103resume.py']:
  names.add((Q/n).relative_to(R).as_posix())
 names.add('qa/war-table-09985/ui.py')
 for pattern in ['full-*.png','delivery-*.png','reference-vs-full-apk.png']:
  names.update(p.relative_to(R).as_posix() for p in Q.glob(pattern))
 for n in names:
  assert (R/n).is_file(),n
  assert (R/n).suffix.lower() not in {'.apk','.jks','.keystore','.key','.pem','.p12'},n
 manifest={n:sha(R/n) for n in sorted(names)}
 with zipfile.ZipFile(B) as old,B.open('rb') as raw,zipfile.ZipFile(O,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
  entries=sorted(old.infolist(),key=lambda e:e.header_offset)
  for i,e in enumerate(entries):
   if e.filename in names:continue
   end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(e.header_offset);cloned=copy.copy(e);cloned.header_offset=new.fp.tell();remaining=end-e.header_offset
   while remaining:
    b=raw.read(min(4*1024*1024,remaining));assert b;new.fp.write(b);remaining-=len(b)
   new.filelist.append(cloned);new.NameToInfo[cloned.filename]=cloned;new.start_dir=new.fp.tell();new._didModify=True
  for n in sorted(names):new.write(R/n,n)
  new.writestr('FFA-099103-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
 with zipfile.ZipFile(O) as z:
  assert len(z.infolist())==len(set(z.namelist()))
  for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
  assert z.testzip() is None
 target=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.103-FFA-Fidelity-Test.apk');assert not target.exists();shutil.copyfile(apk,target);assert sha(target)==installed['sha256']
 result={'apk':str(target),'apkSHA256':installed['sha256'],'source':str(O),'sourceBytes':O.stat().st_size,'sourceSHA256':sha(O),'zipCRCVerified':True,'allPriorSourcePreserved':True,'changedProductionJava':changed,'exactApkInstalledAndChecked':True}
 (Q/'DELIVERY.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
