"""Package the complete retained source with the153 overlay; never include signing inputs."""
from pathlib import Path
import copy,zipfile,json,subprocess,hashlib
R=Path(__file__).resolve().parents[1];Q=R/'work/build-grid-153';O=R/'vendor/native-build-grid-153'
base=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs/Warzone-2100-Android-0.99.152-Research-UI-Test-Source.zip')
output=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs')
output.mkdir(parents=True,exist_ok=True)
out=output/'Warzone-2100-Android-0.99.153-Build-Grid-Test-Source.zip'
if out.exists():raise RuntimeError('Preserve existing source archive')
names=subprocess.check_output(['git','diff','--name-only'],cwd=R,text=True).splitlines()
names += ['README-BUILD-GRID-0.99.153.md']
names += [p.relative_to(R).as_posix() for p in (R/'tools').glob('*build*153.py')]
names += [p.relative_to(R).as_posix() for p in O.rglob('*') if p.is_file() and p.suffix in ['.cpp','.h','.json']]
names += [p.relative_to(R).as_posix() for p in Q.iterdir() if p.is_file() and p.suffix in ['.json','.png','.py','.log','.md','.cjs','.css','.js']]
names += [p.relative_to(R).as_posix() for p in (Q/'probe'/'src').rglob('*.java')]
names += [(Q/'probe'/'AndroidManifest.xml').relative_to(R).as_posix(),(Q/'probe'/'build-probe.py').relative_to(R).as_posix()]
names += [x['file'] for x in json.loads((Q/'INTEGRATION.json').read_text())['engines']]
names += ['app/src/main/assets/warzone/warzone2100-campaign-stock.wasm','app/src/main/assets/warzone/ui/unit-previews.js','app/src/main/assets/warzone/ui/unit-controls-native.js','app/src/main/assets/warzone/ui/unit-selection.js','app/src/main/java/com/rbabbit/blocknight/warzone/UnitVisualSettings.java']
names=list(dict.fromkeys(n for n in names if (R/n).is_file()))
manifest={n:hashlib.sha256((R/n).read_bytes()).hexdigest() for n in names}
with zipfile.ZipFile(base)as old,base.open('rb')as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True)as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset);last={e.filename:e.header_offset for e in entries}
 for i,e in enumerate(entries):
  if e.filename in names or last[e.filename]!=e.header_offset:continue
  end=entries[i+1].header_offset if i+1<len(entries)else old.start_dir;raw.seek(e.header_offset)
  clone=copy.copy(e);clone.header_offset=new.fp.tell();left=end-e.header_offset
  while left:
   b=raw.read(min(8*1024*1024,left))
   if not b:raise RuntimeError('Unexpected end of source archive')
   new.fp.write(b);left-=len(b)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in names:new.write(R/n,n)
 new.writestr('BUILD-GRID-153-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
(Q/'SOURCE.json').write_text(json.dumps({'path':str(out),'bytes':out.stat().st_size,'overlaidFiles':len(names),'priorSourcePreserved':True},indent=2))
print(out,out.stat().st_size)
