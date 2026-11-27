from pathlib import Path
import copy,hashlib,json,zipfile,shutil
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
BASE=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.103-FFA-Fidelity-Source.zip')
OUT=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.104-Menu-Cleanup-Source.zip')
APK=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.104-Menu-Cleanup-Test.apk')
FROZEN=Path('C:/timerApp/releases/0.99.104-menu-cleanup/Warzone-2100-Android-0.99.104-Menu-Cleanup-Test.apk')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 assert not OUT.exists() and not APK.exists() and not FROZEN.exists(),'Never overwrite a previous delivery'
 assert 'BUILD SUCCESSFUL' in (Q/'build-final.log').read_text()
 sourceApk=R/'app/build/outputs/apk/release/app-release.apk'
 FROZEN.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(sourceApk,FROZEN);shutil.copyfile(FROZEN,APK)
 apkHash=sha(FROZEN);assert sha(APK)==apkHash
 names=set(json.loads((Q/'changed-files.json').read_text()))
 names.update(['README-MENU-CLEANUP-0.99.104.md','design-qa.md'])
 with zipfile.ZipFile(BASE) as z:
  previous=set(z.namelist())
  for p in (R/'app/src/main/java').rglob('*.java'):
   n=p.relative_to(R).as_posix()
   if n not in previous or z.read(n)!=p.read_bytes():names.add(n)
 for n in ['SCOPE.md','changed-files.json','build-final.log','package104.py']:names.add((Q/n).relative_to(R).as_posix())
 names.update(p.relative_to(R).as_posix() for p in (Q/'approved').glob('*.png'))
 for n in names:
  assert (R/n).is_file(),n
  assert (R/n).suffix.lower() not in {'.apk','.jks','.keystore','.pem','.key','.p12'},n
 manifest={n:sha(R/n) for n in sorted(names)}
 delivery={'version':'0.99.104','apk':str(APK),'apkSHA256':apkHash,'source':str(OUT),'testsRun':False,'lintRun':False,'emulatorUsed':False,'runtimeVerified':False,'publication':False,'reason':'Explicit user instruction: No testing; user will test APK.'}
 with zipfile.ZipFile(BASE) as old,BASE.open('rb') as raw,zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
  entries=sorted(old.infolist(),key=lambda e:e.header_offset)
  for i,e in enumerate(entries):
   if e.filename in names:continue
   end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(e.header_offset);clone=copy.copy(e);clone.header_offset=new.fp.tell();remaining=end-e.header_offset
   while remaining:
    block=raw.read(min(4*1024*1024,remaining));assert block;new.fp.write(block);remaining-=len(block)
   new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
  for n in sorted(names):new.write(R/n,n)
  new.writestr('MENU-099104-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
  new.writestr('MENU-099104-DELIVERY.json',json.dumps(delivery,indent=2))
 with zipfile.ZipFile(OUT) as z:
  assert len(z.infolist())==len(set(z.namelist()))
  for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
 delivery.update(sourceSHA256=sha(OUT),sourceBytes=OUT.stat().st_size,apkBytes=APK.stat().st_size,completeSourcePreserved=True,sourceOverlayFiles=len(names))
 (Q/'DELIVERY.json').write_text(json.dumps(delivery,indent=2));print(json.dumps(delivery,indent=2))
if __name__=='__main__':main()
