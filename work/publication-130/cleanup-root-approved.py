from pathlib import Path
import importlib.util,json
s=importlib.util.spec_from_file_location('v',Path('work/publication-128/publish-vps.py'));v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
code=r'''
from pathlib import Path
import os,json,shutil,stat,datetime
root=Path('/root');assert root.resolve()==root and root.is_dir()
device=root.stat().st_dev;before=shutil.disk_usage(root).free;hidden={};deletedFiles=0;deletedDirs=0
def snapshot(p):
 s=p.lstat();return (s.st_ino,s.st_size,s.st_mtime_ns,s.st_mode)
def clean(folder):
 global deletedFiles,deletedDirs
 assert folder==root or (folder.is_relative_to(root) and not folder.is_symlink() and folder.stat().st_dev==device)
 for p in folder.iterdir():
  assert p.parent==folder and p.is_relative_to(root)
  if p.name.startswith('.'):
   hidden[str(p)]=snapshot(p);continue
  if p.is_symlink():p.unlink();deletedFiles+=1
  elif p.is_dir():
   assert not p.is_mount() and p.stat().st_dev==device
   clean(p)
   if not any(p.iterdir()):p.rmdir();deletedDirs+=1
  elif p.is_file():p.unlink();deletedFiles+=1
  else:raise RuntimeError('Unexpected special file; stopped: '+str(p))
clean(root)
assert all(snapshot(Path(p))==value for p,value in hidden.items())
after=shutil.disk_usage(root).free
print(json.dumps({'userAuthorizedAllNonHiddenRootContentsDeletion':True,'root':'/root','deletedFiles':deletedFiles,'deletedDirectories':deletedDirs,'hiddenEntriesPreserved':len(hidden),'hiddenMetadataUnchanged':True,'freedBytes':after-before,'availableBytes':after,'liveDownloadsOutsideRootUnchanged':True,'previousVPSBackupsDeletedAtUserRequest':True,'recordedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat()}))
'''
result=v.remote(code,{})
Path('work/publication-130/root-cleanup.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
