"""Publish only the exact user-authorized small132 APK. Preserve old releases/data."""
from pathlib import Path
import importlib.util,json,hashlib,subprocess,uuid,sys,datetime
R=Path.cwd();Q=R/'work/publication-132';spec=importlib.util.spec_from_file_location('old',R/'work/publication-128/publish-vps.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
D=json.loads((R/'work/publication-132/DELIVERY.json').read_text());A=D['smallAPK'];APK=Path(A['delivery'])
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(APK)==A['sha256']=='314eec6c83caaa4a3c288a5456ad0f37b9ca867ca17743bf29c649046127d405' and APK.stat().st_size==287383959
AUTH={'userAuthorizedExactDeliveredAPKPublication':True,'userRequestedVPSAndSourceForgeUpload':True,'version':'0.99.132','sha256':A['sha256'],'bytes':A['bytes'],'approvedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(Q/'AUTHORIZATION.json').write_text(json.dumps(AUTH,indent=2))
if sys.argv[1]=='stage':
 setup=v.SETUP.replace('099128','099132').replace('95000228','95000232')
 candidate={'versionName':'0.99.132','versionCode':95000232,'applicationId':'com.rbabbit.warzonetowers.lab','bytes':A['bytes'],'sha256':A['sha256'],'localAPK':str(APK),'run':'099132-'+uuid.uuid4().hex}
 state=v.remote(setup,candidate);(Q/'vps-candidate-approved.json').write_text(json.dumps(candidate,indent=2));(Q/'vps-staging.json').write_text(json.dumps(state,indent=2))
 print('Uploading exact287 MB user-approved APK',flush=True)
 result=subprocess.run(['scp',*v.OPTIONS,str(APK),v.HOST+':'+state['staging']+'/candidate.apk'],capture_output=True)
 if result.returncode:raise RuntimeError('APK transfer failed; existing feed unchanged')
 check=v.remote("from pathlib import Path;import json,sys,hashlib;p=Path(json.loads(sys.stdin.readline())['path']);print(json.dumps({'bytes':p.stat().st_size,'sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest()}))",{'path':state['staging']+'/candidate.apk'})
 assert check['bytes']==A['bytes'] and check['sha256']==A['sha256'];(Q/'vps-stage-verified.json').write_text(json.dumps(check,indent=2));print('VPS transfer hash verified',flush=True)
elif sys.argv[1]=='promote':
 assert (Q/'sourceforge-files-uploaded.json').exists()
 publish=v.PUBLISH.replace('099128','099132').replace('95000228','95000232').replace('0.99.128','0.99.132').replace('Multiplayer IPv6 support and corrected Android TCP connection acknowledgement/fallback; retained UI, Slots, chat and browser fixes.','Small287.38 MB installer; simplified build previews/menu rows, log-only technical errors and corrected Heavy Gunner art. Existing startup data/network fixes retained. No new gameplay tests; full Google Play bundle supplied separately.')
 publish=publish.replace('userConfirmedExactAPKWorks=True','userAuthorizedExactDeliveredAPKPublication=True,runtimeVerified=False')
 # Retain the previous immutable APK through a hard link in the private backup
 # directory. This avoids allocating a second GB on the small VPS volume.
 publish=publish.replace('shutil.copy2(apk,backup/apk.name)', 'os.link(apk,backup/apk.name)').replace('os.chmod(backup/apk.name,0o600);','')
 try:
  record=v.remote(publish,dict(candidate=json.loads((Q/'vps-candidate-approved.json').read_text()),**json.loads((Q/'vps-staging.json').read_text())))
 except subprocess.CalledProcessError as error:
  print(error.stderr[-2500:],file=sys.stderr);sys.exit(1)
 (Q/'vps-deployment.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
else:raise RuntimeError('stage or promote required')
