"""Preserve the complete 0.99.84 source, overlay the exact effective 0.99.85 source."""
from pathlib import Path
import zipfile,hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[2]
BASE=Path(r'C:/timerApp/releases/Warzone-2100-Android-0.99.84-Maze-Integration-Source.zip')
OUT=Path(r'C:/timerApp/releases/Warzone-2100-Android-0.99.85-War-Table-Source.zip')
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 assert not OUT.exists(),'Never overwrite an existing source delivery.'
 paths=set()
 for prefix in ['app/src/main/java','app/src/main/res','app/src/main/assets/warzone/ui','app/src/main/assets/legal']:
  paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/prefix).rglob('*') if p.is_file())
 for line in subprocess.check_output(['git','diff','--name-only'],cwd=ROOT,text=True).splitlines():
  if (ROOT/line).is_file():paths.add(line)
 paths.update(['README-WAR-TABLE-0.99.85.md','design-qa.md','qa/war-table-09985/RUNTIME.json'])
 for pattern in ['approved/*.png','delivery-*.png','final-*.png','comparisons/*.png']:
  paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'qa/war-table-09985').glob(pattern))
 paths.add('qa/war-table-09985/package-source.py')
 forbidden={'.jks','.keystore','.pem','.key','.p12','.hprof','.apk'}
 for name in paths:
  p=ROOT/name
  assert p.is_file(),name
  assert p.suffix.lower() not in forbidden and not any(s in {'.git','.gradle','build','__pycache__'} for s in p.parts),name
 manifest={name:digest(ROOT/name) for name in sorted(paths)}
 with zipfile.ZipFile(BASE) as old,zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
  for entry in old.infolist():
   if entry.filename not in paths:new.writestr(entry,old.read(entry.filename))
  for name in sorted(paths):new.write(ROOT/name,name)
  new.writestr('WAR-TABLE-09985-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
 with zipfile.ZipFile(OUT) as z:
  for name,expected in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==expected,name
  assert z.testzip() is None
 print(json.dumps({'source':str(OUT),'bytes':OUT.stat().st_size,'sha256':digest(OUT),'effectiveFiles':len(manifest)},indent=2),flush=True)
if __name__=='__main__':main()
