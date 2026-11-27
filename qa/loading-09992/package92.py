from pathlib import Path
import copy,hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
BASE=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.91-Footer-Source.zip');OUT=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.92-Loading-InGame-Source.zip')
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 assert not OUT.exists(),'Preserve releases'
 names={'app/build.gradle.kts','app/src/main/java/com/rbabbit/blocknight/warzone/MainActivity.java','app/src/main/java/com/rbabbit/blocknight/warzone/MultiplayerActivity.java','app/src/main/java/com/rbabbit/blocknight/warzone/RewardsView.java','app/src/main/java/com/rbabbit/blocknight/warzone/InGameTheme.java','app/src/main/java/com/rbabbit/blocknight/warzone/InGameControlDrawable.java','app/src/main/java/com/rbabbit/blocknight/warzone/WarTableLoadingView.java','app/src/main/assets/warzone/ui/wt-loading-092.png','app/src/main/assets/multiplayer/multiplayer.css','README-LOADING-0.99.92.md','design-qa.md'}
 for p in Q.rglob('*'):
  if p.is_file() and p.suffix.lower() not in {'.apk','.zip','.idsig','.pyc'} and '__pycache__' not in p.parts and p.name not in {'source-package.json','DELIVERY.json'}:names.add(p.relative_to(ROOT).as_posix())
 manifest={n:digest(ROOT/n) for n in sorted(names)}
 with zipfile.ZipFile(BASE) as old,BASE.open('rb') as raw,zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
  changed=[]
  for p in (ROOT/'app/src/main/java').rglob('*.java'):
   n=p.relative_to(ROOT).as_posix()
   if n not in old.namelist() or old.read(n)!=p.read_bytes():changed.append(n)
  assert set(changed)=={n for n in names if n.endswith('.java') and n.startswith('app/')},changed
  for p in (ROOT/'app/src/main/assets').rglob('*'):
   if not p.is_file():continue
   n=p.relative_to(ROOT).as_posix()
   if n not in old.namelist():assert n in names,n
   else:
    e=old.getinfo(n)
    import zlib
    crc=0
    with p.open('rb') as f:
     while block:=f.read(4*1024*1024):crc=zlib.crc32(block,crc)
    if e.CRC!=crc:assert n in names,n
  entries=sorted(old.infolist(),key=lambda i:i.header_offset)
  for i,e in enumerate(entries):
   if e.filename in names:continue
   end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(e.header_offset);cloned=copy.copy(e);cloned.header_offset=new.fp.tell();remaining=end-e.header_offset
   while remaining:
    block=raw.read(min(4*1024*1024,remaining));assert block;new.fp.write(block);remaining-=len(block)
   new.filelist.append(cloned);new.NameToInfo[cloned.filename]=cloned;new.start_dir=new.fp.tell();new._didModify=True
  for n in sorted(names):new.write(ROOT/n,n)
  new.writestr('LOADING-09992-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
 with zipfile.ZipFile(OUT) as archive:
  assert len(archive.infolist())==len({e.filename for e in archive.infolist()})
  for n,h in manifest.items():assert hashlib.sha256(archive.read(n)).hexdigest()==h,n
  assert archive.testzip() is None
 result={'source':str(OUT),'sourceSHA256':digest(OUT),'bytes':OUT.stat().st_size,'zipCRCVerified':True,'productionJavaChanged':changed};(Q/'source-package.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
