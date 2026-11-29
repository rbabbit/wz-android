from pathlib import Path
import importlib.util,hashlib,json,base64
Q=Path('work/publication-130');s=importlib.util.spec_from_file_location('v',Path('work/publication-128/publish-vps.py'));v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
readme='''# Warzone 2100 Android 0.99.130

**Small installer: 287 MB.** The first launch downloads **665 MiB** of game data. Select **Download data** on the startup screen. Downloads support pause/resume, and every file is verified before play. After setup, offline modes work without another download. Game data is hosted on the VPS and mirrored on SourceForge.

This release retains the existing direct-APK signing certificate for in-place updates, the multiplayer connection fixes, Slots, chat, command wheels and original Home design.

The separate Google Play AAB contains all data through install-time Play Asset Delivery and does not use the startup downloader.

Files in this folder:

- `Warzone-2100-Android-0.99.130.apk` — small signed Android installer.
- [Matching complete source](https://sourceforge.net/projects/warzone2100-andriod/files/0.99.130/Warzone-2100-Android-0.99.130-Complete-Source.zip/download).
- `VERIFICATION.json` — recorded checks and their limits.
- `SHA256SUMS.txt` — file checksums.

APK SHA-256: `6c85fbb7396224393a23090585d768b9a008abb3688e4546643646601b193c40`  
APK bytes: `287381144`
'''
(Q/'README.md').write_text(readme)
names=['README.md','VERIFICATION.json'];files=[]
for name in names:
 p=Q/name if name=='README.md' else Path('work/direct-data-130')/name;b=p.read_bytes();files.append({'name':name,'data':base64.b64encode(b).decode(),'sha256':hashlib.sha256(b).hexdigest()})
sums='6c85fbb7396224393a23090585d768b9a008abb3688e4546643646601b193c40  Warzone-2100-Android-0.99.130.apk\n154f5934ba658eadc98667197918b2058517d9157bc42b94c1746b8069c84ecc  Warzone-2100-Android-0.99.130-Complete-Source.zip\n'+''.join(f['sha256']+'  '+f['name']+'\n' for f in files)
(Q/'SHA256SUMS.txt').write_text(sums);b=sums.encode();files.append({'name':'SHA256SUMS.txt','data':base64.b64encode(b).decode(),'sha256':hashlib.sha256(b).hexdigest()})
code=r'''
from pathlib import Path
import importlib.util,sys,json,subprocess,base64,shlex,hashlib
x=json.loads(sys.stdin.readline());s=importlib.util.spec_from_file_location('sf','/opt/wz2100-sourceforge/wz2100_sourceforge.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
stage=Path(x['stage']);assert stage.parent==Path('/srv/wz2100/.update-staging') and stage.name.startswith('099130-')
for row in x['files']:
 assert row['name'] in ['README.md','VERIFICATION.json','SHA256SUMS.txt']
 b=base64.b64decode(row['data']);assert hashlib.sha256(b).hexdigest()==row['sha256'];p=stage/row['name'];p.write_bytes(b)
 target=m.SF_REMOTE+':'+m.SF_DIR+'/0.99.130/'+row['name'];rs=['rsync','--timeout=120','--no-motd','-e',shlex.join(['ssh',*m.SSH_OPTIONS])]
 subprocess.run([*rs,'--perms','--chmod=F644',str(p),target],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 check=subprocess.run([*rs,'--checksum','--dry-run','--out-format=%i',str(p),target],check=True,capture_output=True);assert not check.stdout.strip()
print(json.dumps({'READMEAndChecksumsUpdated':True,'sourceLinkCorrected':True,'transferChecksumsVerified':True}))
'''
out=v.remote(code,{'stage':json.loads((Q/'vps-staging.json').read_text())['staging'],'files':files});(Q/'sourceforge-readme-verified.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
