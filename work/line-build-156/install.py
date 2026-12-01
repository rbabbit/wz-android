import qa,json,subprocess
b=json.loads((qa.Q/'BUILD-r4.json').read_text());print(qa.adb('install','-r',b['candidate'],timeout=150).decode(),flush=True)
p=qa.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().removeprefix('package:');assert p.startswith('/data/app/')
sha=qa.adb('shell','sha256sum',p).decode().split()[0];assert sha==b['sha256'];(qa.Q/'INSTALLED.json').write_text(json.dumps({**b,'device':'emulator-5562','sha256':sha},indent=2));print('Installed exact156 candidate '+sha,flush=True)
