from pathlib import Path
import copy,zipfile,json,subprocess,hashlib,shutil
R=Path(__file__).resolve().parents[1];Q=R/'work/unit-previews-151';O=R/'vendor/native-unit-previews-151'
base=Path('C:/timerApp/releases/0.99.150-local/Warzone-2100-Android-0.99.150-Unit-Controls-Test-Source.zip')
out=Path('C:/timerApp/releases/0.99.151-local/Warzone-2100-Android-0.99.151-Native-Unit-Previews-Test-Source.zip')
if out.exists():raise RuntimeError('Preserve prior source archive')
names=subprocess.check_output(['git','diff','--name-only'],cwd=R,text=True).splitlines()
names += ['app/src/main/java/com/rbabbit/blocknight/warzone/UnitVisualSettings.java','README-NATIVE-UNIT-PREVIEWS-0.99.151.md']
names += [p.relative_to(R).as_posix() for p in (R/'tools').glob('*unit-previews*151.py')]
names += [p.relative_to(R).as_posix() for p in O.rglob('*') if p.is_file() and (p.suffix in ['.cpp','.h','.json'] or p.name.endswith('.cpp.orig'))]
names += [p.relative_to(R).as_posix() for p in Q.glob('*') if p.is_file() and p.suffix in ['.json','.png','.py','.log']]
names += ['app/src/main/assets/warzone/warzone2100-campaign-stock.wasm','app/src/main/assets/warzone/ui/unit-previews.js','app/src/main/assets/warzone/ui/unit-controls-native.js','app/src/main/assets/warzone/ui/unit-selection.js']
names += [p.relative_to(R).as_posix() for p in Q.iterdir() if p.is_file() and p.suffix in ['.cjs','.md']]
names=list(dict.fromkeys(names))
manifest={n:hashlib.sha256((R/n).read_bytes()).hexdigest() for n in names}
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset);last={e.filename:e.header_offset for e in entries}
 for i,e in enumerate(entries):
  if e.filename in names or last[e.filename]!=e.header_offset:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(e.header_offset)
  clone=copy.copy(e);clone.header_offset=new.fp.tell();left=end-e.header_offset
  while left:
   b=raw.read(min(8*1024*1024,left))
   if not b:raise RuntimeError('Unexpected end of source archive')
   new.fp.write(b);left-=len(b)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in names:new.write(R/n,n)
 new.writestr('NATIVE-UNIT-PREVIEWS-151-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
(Q/'SOURCE.json').write_text(json.dumps({'path':str(out),'bytes':out.stat().st_size,'overlaidFiles':len(names),'priorSourcePreserved':True},indent=2))
print(out,out.stat().st_size)
