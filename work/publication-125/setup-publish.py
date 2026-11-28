from pathlib import Path
r=Path.cwd();q=r/'work/publication-125'
s=(r/'work/publication-119/publish-github.py').read_text().replace('publication-119','publication-125').replace('0.99.119','0.99.125');(q/'publish-github.py').write_text(s)
# Reuse the guarded staging/backup deployment. Only version, exact candidate and notes change.
s=(r/'work/publication-119/publish-vps.py').read_text().replace('0.99.119','0.99.125').replace('95000219','95000225').replace('099119','099125').replace('Warzone-2100-Android-0.99.125-Rewards-Art-Footer-Feedback-Test.apk','Warzone-2100-Android-0.99.125-Multiplayer-Slots-Test.apk')
s=s.replace('Campaign-style Command Wheel across game modes, Quick Game locks, video download progress, sharp Rewards artwork and responsive footer buttons. Bug fixes and improvements.','Multiplayer chat-focused waiting room, native Quick Chat, Slots picker, Refresh/Hide empty fixes, Campaign-style MP wheel, minimap cleanup, Maze/Crystal fixes and consolidated Settings.')
# Separate transfer from promotion: SourceForge files must be ready first.
s=s[:s.index('\ndef main():')]+'''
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
'''
(q/'publish-vps.py').write_text(s)
