from pathlib import Path
import copy,hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.89-Menu-Fixes-Source.zip')
OUT=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.90-Responsive-Menus-Source.zip')
QA=Path(__file__).resolve().parent
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 assert not OUT.exists(),'Preserve existing release'
 assert (QA/'installed-sha256.json').exists(),'Verify installed delivery APK first'
 names={'app/build.gradle.kts','design-qa.md','README-RESPONSIVE-MENUS-0.99.90.md'}
 for p in (ROOT/'app/src/main/java').rglob('*.java'):names.add(p.relative_to(ROOT).as_posix())
 for p in (ROOT/'app/src/main/assets').rglob('*'):
  if p.is_file() and p.suffix.lower() in {'.css','.js','.html','.json'}:names.add(p.relative_to(ROOT).as_posix())
 for p in QA.rglob('*'):
  if p.is_file() and p.suffix.lower() not in {'.apk','.idsig','.zip','.pyc'} and '__pycache__' not in p.parts and p.name not in {'source-package.json','DELIVERY.json'}:names.add(p.relative_to(ROOT).as_posix())
 manifest={n:digest(ROOT/n) for n in sorted(names)}
 with zipfile.ZipFile(BASE) as old,BASE.open('rb') as raw,zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
  entries=sorted(old.infolist(),key=lambda i:i.header_offset)
  assert len(entries)==len({e.filename for e in entries})
  for i,e in enumerate(entries):
   if e.filename in names:continue
   end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(e.header_offset);cloned=copy.copy(e);cloned.header_offset=new.fp.tell();remaining=end-e.header_offset
   while remaining:
    block=raw.read(min(4*1024*1024,remaining));assert block;new.fp.write(block);remaining-=len(block)
   new.filelist.append(cloned);new.NameToInfo[cloned.filename]=cloned;new.start_dir=new.fp.tell();new._didModify=True
  for n in sorted(names):new.write(ROOT/n,n)
  new.writestr('RESPONSIVE-09990-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
 with zipfile.ZipFile(OUT) as archive,zipfile.ZipFile(BASE) as old:
  assert len(archive.infolist())==len({e.filename for e in archive.infolist()})
  for n,expected in manifest.items():assert hashlib.sha256(archive.read(n)).hexdigest()==expected,n
  for e in old.infolist():
   if e.filename not in names:
    cur=archive.getinfo(e.filename);assert (cur.CRC,cur.file_size,cur.compress_size)==(e.CRC,e.file_size,e.compress_size)
  assert archive.testzip() is None
 result={'source':str(OUT),'sourceBytes':OUT.stat().st_size,'sourceSHA256':digest(OUT),'overlayFiles':len(names),'zipCRCVerified':True};(QA/'source-package.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
