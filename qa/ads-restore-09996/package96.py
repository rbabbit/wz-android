from pathlib import Path
import copy,hashlib,json,zipfile,zlib,time
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
B=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.95-Maps-Header-Source.zip');O=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.96-Ads-Test-Source.zip')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 assert not O.exists()
 d=json.loads((Q/'build.json').read_text());assert json.loads((Q/'installed.json').read_text())['matches'] and json.loads((Q/'journey.json').read_text())['nativeMapLaunchAndReturn'] and json.loads((Q/'restored.json').read_text())['displayRestored'] and sha(Path(d['apk']))==d['sha256']
 names={'app/build.gradle.kts','app/src/main/java/com/rbabbit/blocknight/warzone/MapMonetisation.java','app/src/main/java/com/rbabbit/blocknight/warzone/QuickGameSetupView.java','app/src/main/java/com/rbabbit/blocknight/warzone/MapsSetupView.java','tools/build-normal-apk.py','tools/build-play-release.py','AGENTS.md','README-ADS-RESTORE-0.99.96.md'}
 for p in Q.rglob('*'):
  if p.is_file() and p.suffix.lower() not in {'.apk','.aab','.apks','.zip','.pyc','.class','.dex'} and '__pycache__' not in p.parts and p.name not in {'source-package.json','DELIVERY.json'}:names.add(p.relative_to(R).as_posix())
 manifest={n:sha(R/n) for n in sorted(names)}
 with zipfile.ZipFile(B) as old,B.open('rb') as raw,zipfile.ZipFile(O,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
  changed=[]
  for p in (R/'app/src/main/java').rglob('*.java'):
   n=p.relative_to(R).as_posix()
   if n not in old.namelist() or old.read(n)!=p.read_bytes():changed.append(n)
  assert sorted(changed)==['app/src/main/java/com/rbabbit/blocknight/warzone/MapMonetisation.java','app/src/main/java/com/rbabbit/blocknight/warzone/MapsSetupView.java','app/src/main/java/com/rbabbit/blocknight/warzone/QuickGameSetupView.java'],changed
  entries=sorted(old.infolist(),key=lambda e:e.header_offset)
  for i,e in enumerate(entries):
   if e.filename in names:continue
   end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(e.header_offset);cloned=copy.copy(e);cloned.header_offset=new.fp.tell();remaining=end-e.header_offset
   while remaining:
    b=raw.read(min(4*1024*1024,remaining));assert b;new.fp.write(b);remaining-=len(b)
   new.filelist.append(cloned);new.NameToInfo[cloned.filename]=cloned;new.start_dir=new.fp.tell();new._didModify=True
  for n in sorted(names):new.write(R/n,n)
  new.writestr('ADS-RESTORE-09996-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
 with zipfile.ZipFile(O) as z:
  assert len(z.infolist())==len(set(z.namelist()))
  for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
  assert z.testzip() is None
 result={'source':str(O),'bytes':O.stat().st_size,'sha256':sha(O),'zipCRCVerified':True,'allPriorSourcePreserved':True,'privateSigningInputsIncluded':False,'productionJavaChanged':changed};(Q/'source-package.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
