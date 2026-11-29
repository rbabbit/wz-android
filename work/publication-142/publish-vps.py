from pathlib import Path
import importlib.util,json,hashlib,subprocess,uuid,sys
R=Path.cwd();Q=R/'work/publication-142'
spec=importlib.util.spec_from_file_location('v',R/'work/publication-128/publish-vps.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
d=json.loads((Q/'DELIVERY.json').read_text());a=d['smallAPK'];apk=Path(a['delivery'])
with apk.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==a['sha256']=='db42de790cb451b723ed5a2eaee04485be69a4bca66c258bc5d54c8426c6f48c'
if sys.argv[1]=='stage':
    candidate={'versionName':'0.99.142','versionCode':95000242,'applicationId':'com.rbabbit.warzonetowers.lab','bytes':a['bytes'],'sha256':a['sha256'],'localAPK':str(apk),'run':'099142-'+uuid.uuid4().hex}
    stage=v.remote(v.SETUP.replace('099128','099142').replace('95000228','95000242'),candidate)
    (Q/'vps-candidate-approved.json').write_text(json.dumps(candidate,indent=2));(Q/'vps-staging.json').write_text(json.dumps(stage,indent=2))
    subprocess.run(['scp',*v.OPTIONS,str(apk),v.HOST+':'+stage['staging']+'/candidate.apk'],check=True)
    check=v.remote("from pathlib import Path;import json,sys,hashlib;p=Path(json.loads(sys.stdin.readline())['path']);print(json.dumps({'bytes':p.stat().st_size,'sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest()}))",{'path':stage['staging']+'/candidate.apk'})
    assert check['bytes']==a['bytes'] and check['sha256']==a['sha256'];(Q/'vps-stage-verified.json').write_text(json.dumps(check,indent=2));print('Exact tested APK staged and hash verified',flush=True)
elif sys.argv[1]=='promote':
    assert (Q/'sourceforge-files-uploaded.json').exists() and (Q/'github-source-verified.json').exists()
    publish=v.PUBLISH.replace('099128','099142').replace('95000228','95000242').replace('0.99.128','0.99.142')
    old='Multiplayer IPv6 support and corrected Android TCP connection acknowledgement/fallback; retained UI, Slots, chat and browser fixes.'
    assert repr(old) in publish
    publish=publish.replace(repr(old),repr((Q/'update-notes.txt').read_text().strip()))
    publish=publish.replace('userConfirmedExactAPKWorks=True','userAuthorizedExactTestedAPKPublication=True')
    publish=publish.replace('shutil.copy2(apk,backup/apk.name)','os.link(apk,backup/apk.name)').replace('os.chmod(backup/apk.name,0o600);','')
    record=v.remote(publish,dict(candidate=json.loads((Q/'vps-candidate-approved.json').read_text()),**json.loads((Q/'vps-staging.json').read_text())))
    (Q/'vps-deployment.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
