from pathlib import Path
import copy,hashlib,json,zipfile,zlib
ROOT=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
BASE=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.92-Loading-InGame-Source.zip')
OUT=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.93-Maze-Voice-Source.zip')
MASTERS=Path('C:/timerApp/releases/maze-narration-09993-masters')
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 assert not OUT.exists(),'Preserve existing releases'
 delivery=json.loads((Q/'apk-package.json').read_text());assert delivery['installedMatches'] and digest(Path(delivery['apk']))==delivery['apkSHA256']
 names={'app/build.gradle.kts','app/src/main/java/com/rbabbit/blocknight/warzone/MainActivity.java','app/src/main/java/com/rbabbit/blocknight/warzone/MazeEscortCampaign.java','app/src/main/java/com/rbabbit/blocknight/warzone/MazeNarrationPlayer.java','app/src/main/assets/warzone/world-build.js','app/src/main/assets/warzone/maze-campaign.json','README-MAZE-VOICE-0.99.93.md','design-qa.md'}
 names.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'app/src/main/assets/warzone/maze-voice').rglob('*') if p.is_file())
 for p in Q.rglob('*'):
  if p.is_file() and p.suffix.lower() not in {'.apk','.zip','.idsig','.pyc','.class','.dex'} and not any(x in {'__pycache__','classes','dex'} for x in p.parts) and p.name not in {'source-package.json','DELIVERY.json'}:names.add(p.relative_to(ROOT).as_posix())
 manifest={n:digest(ROOT/n) for n in sorted(names)}
 extra={'audio-masters/maze-narration-09993/'+p.name:p for p in sorted(MASTERS.glob('*.wav'))};assert len(extra)==15
 manifest.update({n:digest(p) for n,p in extra.items()})
 with zipfile.ZipFile(BASE) as old,BASE.open('rb') as raw,zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
  oldnames=set(old.namelist());changed=[]
  for p in (ROOT/'app/src/main/java').rglob('*.java'):
   n=p.relative_to(ROOT).as_posix()
   if n not in oldnames or old.read(n)!=p.read_bytes():changed.append(n)
  assert set(changed)=={n for n in names if n.endswith('.java') and n.startswith('app/')},changed
  for p in (ROOT/'app/src/main/assets').rglob('*'):
   if not p.is_file():continue
   n=p.relative_to(ROOT).as_posix()
   if n not in oldnames:assert n in names,n
   else:
    crc=0
    with p.open('rb') as f:
     while block:=f.read(4*1024*1024):crc=zlib.crc32(block,crc)
    if old.getinfo(n).CRC!=crc:assert n in names,n
  entries=sorted(old.infolist(),key=lambda e:e.header_offset)
  for i,e in enumerate(entries):
   if e.filename in names:continue
   end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(e.header_offset);cloned=copy.copy(e);cloned.header_offset=new.fp.tell();remaining=end-e.header_offset
   while remaining:
    block=raw.read(min(4*1024*1024,remaining));assert block;new.fp.write(block);remaining-=len(block)
   new.filelist.append(cloned);new.NameToInfo[cloned.filename]=cloned;new.start_dir=new.fp.tell();new._didModify=True
  for n in sorted(names):new.write(ROOT/n,n)
  for n,p in extra.items():new.write(p,n)
  new.writestr('MAZE-VOICE-09993-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
 with zipfile.ZipFile(OUT) as z:
  assert len(z.infolist())==len({e.filename for e in z.infolist()})
  for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
  assert z.testzip() is None
 result={'source':str(OUT),'sourceSHA256':digest(OUT),'bytes':OUT.stat().st_size,'zipCRCVerified':True,'productionJavaChanged':changed,'uncompressedAudioMastersIncluded':15};(Q/'source-package.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
