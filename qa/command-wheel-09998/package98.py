from pathlib import Path
import copy,hashlib,json,zipfile,shutil
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
B=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.97-Command-Wheel-Source.zip')
O=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.98-Command-Wheel-Source.zip')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 assert not O.exists()
 info=json.loads((Q/'installed-3.json').read_text());apk=Path(info['apk']);assert info['installedMatches'] and sha(apk)==info['sha256']
 assert (Q/'VERIFICATION.md').exists()
 names={'AGENTS.md','README-COMMAND-WHEEL-0.99.98.md','app/build.gradle.kts','app/src/main/assets/guide/guide.js'}
 for n in ['BattleControls','GraphicsSetupView','HomeLayout087','HomeModesView','InGameUiSettings','MainActivity','MultiplayerActivity']:names.add('app/src/main/java/com/rbabbit/blocknight/warzone/'+n+'.java')
 for n in ['command-wheel.js','command-wheel.css','command-wheel-base.png','command-wheel-active.png','command-wheel-brand.png','command-wheel-radar-frame.png','command-wheel-north.png']:names.add('app/src/main/assets/warzone/ui/'+n)
 for n in ['factory','menu','users','sign-out','demolish','fast-forward','play']:names.add('app/src/main/assets/warzone/ui/icons/'+n+'.svg')
 for p in Q.rglob('*'):
  if p.is_file() and p.suffix.lower() not in {'.apk','.aab','.apks','.zip','.pyc','.class','.dex'} and not any(x in p.parts for x in ['__pycache__','classes','dex']) and p.name not in {'source-package.json','DELIVERY.json'}:names.add(p.relative_to(R).as_posix())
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
  new.writestr('COMMAND-WHEEL-09998-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
 with zipfile.ZipFile(O) as z:
  assert len(z.infolist())==len(set(z.namelist()))
  for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
  assert z.testzip() is None
 result={'source':str(O),'bytes':O.stat().st_size,'sha256':sha(O),'zipCRCVerified':True,'allPriorSourcePreserved':True,'privateSigningInputsIncluded':False,'productionJavaChanged':changed}
 (Q/'source-package.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
 target=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.98-Command-Wheel-Test.apk');assert not target.exists();shutil.copyfile(apk,target);assert sha(target)==info['sha256'];print(target)
if __name__=='__main__':main()
