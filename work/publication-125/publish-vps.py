"""Publish the authorized 0.99.125 website APK after hash-bound release checks."""
from pathlib import Path
from hashlib import file_digest
import base64
import json
import shlex
import subprocess
import uuid

OUT = Path(__file__).resolve().parent
APK = Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.125-Multiplayer-Slots-Test.apk')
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
if not re.fullmatch(r'099125-[a-f0-9]{32}',request['run']):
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
if expected['applicationId']!='com.rbabbit.warzonetowers.lab' or expected['versionCode']>=95000225:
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
if stagefolder.parent!=Path('/srv/wz2100/.update-staging') or not re.fullmatch(r'099125-[a-f0-9]{32}',stagefolder.name):raise RuntimeError('Unexpected staging path')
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
 backup=private/(stamp+'-'+old['versionName']+'-before-0.99.125');backup.mkdir(mode=0o700)
 shutil.copy2(apk,backup/apk.name);shutil.copy2(feedfile,backup/feedfile.name)
 os.chmod(backup/apk.name,0o600);os.chmod(backup/feedfile.name,0o600)
 syncfile(backup/apk.name);syncfile(backup/feedfile.name);syncfolder(backup)
 feed=dict(schemaVersion=1,applicationId='com.rbabbit.warzonetowers.lab',versionCode=95000225,versionName='0.99.125',apkUrl='https://wz2100.uk/downloads/warzone/warzone2100-andriod.apk',sizeBytes=new['bytes'],sha256=new['sha256'],notes='Multiplayer chat-focused waiting room, native Quick Chat, Slots picker, Refresh/Hide empty fixes, Campaign-style MP wheel, minimap cleanup, Maze/Crystal fixes and consolidated Settings.')
 feedstage=folder/('.latest-099125-'+stamp+'.json')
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
   rollback=folder/('.rollback-099125-'+stamp+'.apk')
   shutil.copy2(backup/apk.name,rollback);os.chmod(rollback,0o644);syncfile(rollback);os.replace(rollback,apk)
   oldfeedstage=folder/('.rollback-099125-'+stamp+'.json')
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
    import sys
    d=json.loads(Path('work/mp-slots-125/DELIVERY.json').read_text())
    proofs=json.loads(Path('work/mp-slots-125/VERIFICATION.json').read_text())
    assert proofs['allRecordedChecksPassed'] and proofs['checks']==21
    if sys.argv[1]=='stage':
        run='099125-'+uuid.uuid4().hex
        with APK.open('rb') as stream:digest=file_digest(stream,'sha256').hexdigest()
        assert digest==d['apkSHA256']
        candidate=dict(versionName='0.99.125',versionCode=95000225,applicationId='com.rbabbit.warzonetowers.lab',bytes=APK.stat().st_size,sha256=digest,localAPK=str(APK),run=run)
        (OUT/'vps-candidate.json').write_text(json.dumps(candidate,indent=2))
        prepared=remote(SETUP,candidate);(OUT/'vps-staging.json').write_text(json.dumps(prepared,indent=2));print('Uploading exact APK to private staging',flush=True)
        subprocess.run(['scp',*OPTIONS,str(APK),HOST+':'+prepared['staging']+'/candidate.apk'],check=True)
        check=remote("from pathlib import Path;from hashlib import file_digest;import json,sys;p=Path(json.loads(sys.stdin.readline())['path']);print(json.dumps({'size':p.stat().st_size,'sha256':file_digest(p.open('rb'),'sha256').hexdigest()}))",{'path':prepared['staging']+'/candidate.apk'})
        assert check['size']==candidate['bytes'] and check['sha256']==candidate['sha256'];(OUT/'vps-stage-verified.json').write_text(json.dumps(check,indent=2));print('VPS stage hash/size verified',flush=True)
    elif sys.argv[1]=='promote':
        candidate=json.loads((OUT/'vps-candidate.json').read_text());prepared=json.loads((OUT/'vps-staging.json').read_text())
        assert (OUT/'github-published.json').exists() and (OUT/'sourceforge-verified.json').exists()
        record=remote(PUBLISH,dict(candidate=candidate,**prepared));(OUT/'vps-deployment.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2),flush=True)
    else:raise ValueError('stage or promote required')
if __name__=='__main__':main()
