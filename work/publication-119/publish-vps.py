"""Publish the authorized 0.99.119 website APK after hash-bound release checks."""
from pathlib import Path
from hashlib import file_digest
import base64
import json
import shlex
import subprocess
import uuid

OUT = Path(__file__).resolve().parent
APK = Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.119-Rewards-Art-Footer-Feedback-Test.apk')
HOST = 'root@wz2100.uk'
OPTIONS = ['-i', str(Path.home() / '.ssh/rbot_botmaker_ed25519'),
           '-o', 'BatchMode=yes', '-o', 'StrictHostKeyChecking=yes',
           '-o', 'ConnectTimeout=20', '-o', 'LogLevel=ERROR']


def remote(source, payload):
    encoded = base64.b64encode(source.encode()).decode()
    code = 'import base64;exec(base64.b64decode(' + repr(encoded) + '))'
    result = subprocess.run(['ssh', *OPTIONS, HOST, 'python3 -c ' + shlex.quote(code)],
                            input=json.dumps(payload) + '\n', capture_output=True,
                            text=True, check=True)
    return json.loads(result.stdout)


SETUP = r'''
from pathlib import Path
import json, os, re, shutil, sys
request=json.loads(sys.stdin.readline())
folder=Path('/srv/wz2100/public/downloads/warzone')
stagebase=Path('/srv/wz2100/.update-staging')
if folder.resolve()!=folder or not folder.is_dir():
 raise RuntimeError('Unexpected canonical folder')
if not re.fullmatch(r'099119-[a-f0-9]{32}',request['run']):
 raise RuntimeError('Unexpected staging name')
stagebase.mkdir(mode=0o700,exist_ok=True)
if stagebase.is_symlink() or stagebase.resolve()!=stagebase:
 raise RuntimeError('Unexpected staging folder')
if shutil.disk_usage(folder).free < 2*request['bytes']+32*1024*1024:
 raise RuntimeError('Insufficient free storage to retain existing release and upload')
feedfile=folder/'latest.json';apk=folder/'warzone2100-andriod.apk'
if not feedfile.is_file() or feedfile.is_symlink() or not apk.is_file() or apk.is_symlink():
 raise RuntimeError('Unexpected existing release files')
expected=json.loads(feedfile.read_text())
if expected['applicationId']!='com.rbabbit.warzonetowers.lab' or expected['versionCode']>=95000219:
 raise RuntimeError('Unexpected existing release identity/version')
stage=stagebase/request['run'];stage.mkdir(mode=0o700)
if os.stat(stage).st_dev!=os.stat(folder).st_dev:
 raise RuntimeError('Staging and canonical APK are not on the same filesystem')
print(json.dumps(dict(staging=str(stage),expected=expected)))
'''


PUBLISH = r'''
from pathlib import Path
from hashlib import file_digest
from datetime import datetime, timezone
import fcntl, json, os, re, shutil, sys
request=json.loads(sys.stdin.readline());new=request['candidate'];expected=request['expected']
folder=Path('/srv/wz2100/public/downloads/warzone')
private=Path('/root/warzone-update-backups')
stagefolder=Path(request['staging']);stage=stagefolder/'candidate.apk'
if folder.resolve()!=folder or not folder.is_dir():raise RuntimeError('Unexpected canonical folder')
if stagefolder.parent!=Path('/srv/wz2100/.update-staging') or not re.fullmatch(r'099119-[a-f0-9]{32}',stagefolder.name):raise RuntimeError('Unexpected staging path')
if stagefolder.resolve()!=stagefolder or stage.is_symlink() or not stage.is_file():raise RuntimeError('Unexpected staged file')
apk=folder/'warzone2100-andriod.apk';feedfile=folder/'latest.json'
for p in (apk,feedfile):
 if p.is_symlink() or not p.is_file():raise RuntimeError('Unexpected existing canonical file')
private.mkdir(mode=0o700,exist_ok=True)
if private.is_symlink() or private.resolve()!=private:raise RuntimeError('Unexpected backup path')
lockpath=private/'deployment.lock'
if lockpath.is_symlink():raise RuntimeError('Unexpected lock path')
def digest(path):
 with path.open('rb') as stream:return file_digest(stream,'sha256').hexdigest()
def syncfile(path):
 with path.open('rb') as stream:os.fsync(stream.fileno())
def syncfolder(path):
 fd=os.open(str(path),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
with lockpath.open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 old=json.loads(feedfile.read_text())
 if old!=expected:raise RuntimeError('Feed changed during upload; publication stopped')
 if old['versionCode']>=new['versionCode']:raise RuntimeError('Refusing downgrade or duplicate release')
 if apk.stat().st_size!=old['sizeBytes'] or digest(apk)!=old['sha256']:raise RuntimeError('Previous release APK/feed differ')
 if stage.stat().st_size!=new['bytes'] or digest(stage)!=new['sha256']:raise RuntimeError('Transferred APK bytes/hash differ from local delivery')
 stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+stagefolder.name[-8:]
 backup=private/(stamp+'-'+old['versionName']+'-before-0.99.119');backup.mkdir(mode=0o700)
 shutil.copy2(apk,backup/apk.name);shutil.copy2(feedfile,backup/feedfile.name)
 os.chmod(backup/apk.name,0o600);os.chmod(backup/feedfile.name,0o600)
 syncfile(backup/apk.name);syncfile(backup/feedfile.name);syncfolder(backup)
 feed=dict(schemaVersion=1,applicationId='com.rbabbit.warzonetowers.lab',versionCode=95000219,versionName='0.99.119',apkUrl='https://wz2100.uk/downloads/warzone/warzone2100-andriod.apk',sizeBytes=new['bytes'],sha256=new['sha256'],notes='Campaign-style Command Wheel across game modes, Quick Game locks, video download progress, sharp Rewards artwork and responsive footer buttons. Bug fixes and improvements.')
 feedstage=folder/('.latest-099119-'+stamp+'.json')
 with feedstage.open('x',encoding='utf-8') as out:
  out.write(json.dumps(feed,indent=2)+'\n');out.flush();os.fsync(out.fileno())
 os.chmod(feedstage,0o644);os.chmod(stage,0o644);syncfile(stage)
 replaced=False
 try:
  os.replace(stage,apk);replaced=True
  os.replace(feedstage,feedfile)
  syncfolder(folder)
 except BaseException:
  if replaced:
   rollback=folder/('.rollback-099119-'+stamp+'.apk')
   shutil.copy2(backup/apk.name,rollback);os.chmod(rollback,0o644);syncfile(rollback);os.replace(rollback,apk)
   oldfeedstage=folder/('.rollback-099119-'+stamp+'.json')
   shutil.copy2(backup/feedfile.name,oldfeedstage);os.chmod(oldfeedstage,0o644);syncfile(oldfeedstage);os.replace(oldfeedstage,feedfile)
   syncfolder(folder)
  raise
 record=dict(published=True,feed=feed,previousVersion=old['versionName'],backup=str(backup),previousAPKPreserved=True,previousFeedPreserved=True,stagedSHA256Verified=True,actualBytes=new['bytes'],actualSHA256=new['sha256'],atomicAPKThenFeed=True,locked=True,siteOrCaddyEdits=False,testsRun=True,emulatorUsed=True,externalHTTPVerification=False,recordedUTC=datetime.now(timezone.utc).isoformat())
 with (backup/'deployment.json').open('x',encoding='utf-8') as out:
  out.write(json.dumps(record,indent=2)+'\n');out.flush();os.fsync(out.fileno())
 syncfolder(backup)
 print(json.dumps(record))
'''


def main():
    delivery=json.loads(Path('work/rewards-feedback-119/DELIVERY.json').read_text())
    proofs=json.loads(Path('work/rewards-feedback-119/VERIFICATION.json').read_text())
    assert delivery['apkSHA256']==proofs['exactInstalledAPK_SHA256']=='e8ff5e46bb80fdf1b0137f2d3250826c05a6f56b9b47c9c0d7cadcb025f0c6b5'
    assert all(x['passed'] for x in proofs['checks'])
    run = '099119-' + uuid.uuid4().hex
    with APK.open('rb') as stream:
        digest = file_digest(stream, 'sha256').hexdigest()
    candidate = dict(versionName='0.99.119', versionCode=95000219, applicationId='com.rbabbit.warzonetowers.lab',
                     bytes=APK.stat().st_size, sha256=digest, localAPK=str(APK), run=run)
    (OUT / 'vps-candidate.json').write_text(json.dumps(candidate, indent=2)+'\n')
    assert candidate['sha256']==delivery['apkSHA256'], 'Candidate changed after tests'
    print(f'Local delivery: {candidate["bytes"]:,} bytes; SHA256 {digest}', flush=True)
    prepared = remote(SETUP, candidate)
    (OUT / 'vps-previous-feed.json').write_text(json.dumps(prepared['expected'], indent=2)+'\n')
    (OUT / 'vps-staging.json').write_text(json.dumps(prepared, indent=2)+'\n')
    print('Uploading exact signed web APK to private staging...', flush=True)
    subprocess.run(['scp', *OPTIONS, str(APK), HOST+':'+prepared['staging']+'/candidate.apk'], check=True)
    print('Upload complete; preserving previous release and promoting APK/feed under lock...', flush=True)
    record = remote(PUBLISH, dict(candidate=candidate, **prepared))
    (OUT / 'vps-deployment.json').write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps(record, indent=2), flush=True)


if __name__ == '__main__':
    main()
