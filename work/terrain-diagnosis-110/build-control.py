from pathlib import Path
import subprocess,shutil,hashlib,json
r=Path.cwd();q=r/'work/terrain-diagnosis-110';p=r/'app/src/main/assets/warzone/index.html';backup=q/'index-before.html'
assert not backup.exists();backup.write_bytes(p.read_bytes())
b=(r/'work/quick-speed-110/build110.py').read_text();(q/'build-diagnostic.py').write_text(b)
s=p.read_text();needle="      Module.arguments = ['--configdir='+wz_js_get_config_dir_path()];";assert s.count(needle)==1
edit=p.with_suffix('.diagnostic.tmp');edit.write_text(s.replace(needle,needle+"\n      Module.arguments.push('--notexturecompression'); // Temporary diagnosis only"));edit.replace(p)
try:
 subprocess.run(['python',str(q/'build-diagnostic.py')],check=True)
 apk=q/'DIAGNOSTIC-ONLY-110-no-texture-compression.apk';shutil.copyfile(r/'app/build/outputs/apk/release/app-release.apk',apk)
 with apk.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
 (q/'diagnostic-build.json').write_text(json.dumps({'apk':str(apk),'sha256':digest,'change':'Only index.html adds --notexturecompression; version110; diagnostic only; source restored after build'},indent=2))
 print(digest,flush=True)
finally:
 restore=p.with_suffix('.restore.tmp');restore.write_bytes(backup.read_bytes());restore.replace(p)
