from pathlib import Path
import copy,hashlib,json,zipfile,shutil
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
B=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.99-Notifications-Source.zip')
O=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.100-Notifications-Source.zip')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 assert not O.exists()
 info=json.loads((Q/'installed-8.json').read_text());apk=Path(info['apk']);assert info['installedMatches'] and sha(apk)==info['sha256']
 assert (Q/'VERIFICATION.md').exists()
 names={'AGENTS.md','README-NOTIFICATIONS-0.99.100.md','app/build.gradle.kts','app/src/main/java/com/rbabbit/blocknight/warzone/MainActivity.java','app/src/main/assets/warzone-towers-notices.js','app/src/main/assets/warzone/ui/battle-notifications.css','tools/build-native-notifications-099.py','tools/integrate-native-notifications-099.py'}
 with zipfile.ZipFile(B) as base:
  for p in (R/'app/src/main/java').rglob('*.java'):
   n=p.relative_to(R).as_posix()
   if n not in base.namelist() or base.read(n)!=p.read_bytes():names.add(n)
 for p in Q.iterdir():
  if p.is_file() and p.suffix.lower() in {'.md','.py'}:names.add(p.relative_to(R).as_posix())
 for n in ['budget.json','installed-8.json','apk-payload.json','cleanup.json','runtime-stop.json']:
  names.add((Q/n).relative_to(R).as_posix())
 for n in ['41-final-victory-black-white.jpg','51-final-defeat-banner.jpg','52-final-tablet-defeat-receipt.jpg','57-exact-apk-disconnect-notice.jpg','65-exact8-home.jpg','66-exact8-native-ffa-launch.jpg','67-exact8-native-console-history-attempt.jpg']:
  if (Q/n).exists():names.add((Q/n).relative_to(R).as_posix())
 manifest={n:sha(R/n) for n in sorted(names)}
 with zipfile.ZipFile(B) as old,B.open('rb') as raw,zipfile.ZipFile(O,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
  changed=[]
  for p in (R/'app/src/main/java').rglob('*.java'):
   n=p.relative_to(R).as_posix()
   if n not in old.namelist() or old.read(n)!=p.read_bytes():changed.append(n)
  assert set(changed)<=names,changed
  entries=sorted(old.infolist(),key=lambda e:e.header_offset)
  for i,e in enumerate(entries):
   if e.filename in names:continue
   end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(e.header_offset);cloned=copy.copy(e);cloned.header_offset=new.fp.tell();remaining=end-e.header_offset
   while remaining:
    b=raw.read(min(4*1024*1024,remaining));assert b;new.fp.write(b);remaining-=len(b)
   new.filelist.append(cloned);new.NameToInfo[cloned.filename]=cloned;new.start_dir=new.fp.tell();new._didModify=True
  for n in sorted(names):new.write(R/n,n)
  new.writestr('NOTIFICATIONS-099100-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
 with zipfile.ZipFile(O) as z:
  assert len(z.infolist())==len(set(z.namelist()))
  for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
  assert z.testzip() is None
 result={'source':str(O),'bytes':O.stat().st_size,'sha256':sha(O),'zipCRCVerified':True,'allPriorSourcePreserved':True,'privateSigningInputsIncluded':False,'productionJavaChanged':changed}
 (Q/'source-package.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
 target=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.100-Notifications-Test.apk');assert not target.exists();shutil.copyfile(apk,target);assert sha(target)==info['sha256'];print(target)
if __name__=='__main__':main()
