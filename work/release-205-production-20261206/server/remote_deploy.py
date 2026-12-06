"""Root-invoked deployment helper. This file does nothing unless explicitly run.

JSON request stdin: phase=prepare|activate|rollback, run, manifest, files base64,
transform base64. No credentials/configuration/private data returned.
"""
from base64 import b64decode
from contextlib import closing
from datetime import datetime,timezone
from hashlib import sha256
import ast
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import sqlite3
import subprocess
import sys
from urllib.request import urlopen

request=json.load(sys.stdin)
phase=request['phase'];run=request['run']
if phase not in {'prepare','activate','rollback'} or not re.fullmatch(r'[a-zA-Z0-9_-]{1,80}',run):raise ValueError('invalid_phase_or_run')
service=Path('/opt/wz2100-mode-totals');caddy=Path('/etc/caddy/Caddyfile')
database=Path('/var/lib/wz2100-mode-totals/counts.sqlite3')
qa_dir=Path('/var/lib/wz2100-mode-totals-qa205');qa_db=qa_dir/'counts.sqlite3'
backup=Path('/root')/('warzone-telemetry205-before-'+run)
stage=backup/'staged'
unit=Path('/etc/systemd/system/wz2100-mode-totals-qa205.service')
allowed={'wz2100_mode_totals.py','wz2100_schema3.py','wz2100_public_battles.py'}
digest=lambda path:sha256(path.read_bytes()).hexdigest()
def command(arguments):
    result=subprocess.run(arguments,capture_output=True,text=True)
    if result.returncode:raise RuntimeError('command_failed:'+Path(arguments[0]).name)
    return result.stdout
def health(port):
    with urlopen('http://127.0.0.1:'+str(port)+'/internal/telemetry-health.json',timeout=5) as response:return json.load(response)
def check_files(manifest):
    for name,record in manifest['files'].items():
        if name not in allowed or digest(stage/name)!=record['sha256']:raise RuntimeError('staged_file_mismatch')
def replace(target,source):
    temporary=target.with_name(target.name+'.telemetry205.tmp')
    shutil.copy2(source,temporary)
    if target.exists():
        prior=target.stat();os.chown(temporary,prior.st_uid,prior.st_gid);os.chmod(temporary,prior.st_mode&0o777)
    else:os.chmod(temporary,0o644)
    os.replace(temporary,target)

if phase=='prepare':
    manifest=request['manifest']
    if set(manifest['files'])!=allowed:raise ValueError('file_scope')
    if digest(caddy)!=manifest['baseline']['caddySHA256']:raise RuntimeError('caddy_baseline_changed')
    for name,expected in manifest['baseline']['files'].items():
        if digest(service/name)!=expected:raise RuntimeError('production_source_baseline_changed')
    if backup.exists() or unit.exists() or qa_dir.exists():raise RuntimeError('preserve_existing_stage_or_private_db')
    backup.mkdir(mode=0o700);stage.mkdir(mode=0o700)
    shutil.copy2(caddy,backup/'Caddyfile.before')
    for name in allowed:
        if (service/name).exists():shutil.copy2(service/name,backup/(name+'.before'))
    with closing(sqlite3.connect('file:'+str(database)+'?mode=ro',uri=True,timeout=5)) as source,closing(sqlite3.connect(backup/'counts-before.sqlite3')) as destination:
        source.backup(destination)
        if destination.execute('PRAGMA quick_check').fetchone()[0]!='ok':raise RuntimeError('backup_integrity')
    for name,record in manifest['files'].items():
        data=b64decode(request['files'][name],validate=True)
        if sha256(data).hexdigest()!=record['sha256']:raise RuntimeError('payload_digest')
        ast.parse(data);(stage/name).write_bytes(data)
    namespace={};exec(b64decode(request['transform'],validate=True),namespace)
    candidate=namespace['transform'](caddy.read_text())
    (stage/'Caddyfile').write_text(candidate)
    command(['caddy','validate','--config',str(stage/'Caddyfile'),'--adapter','caddyfile'])
    props=command(['systemctl','show','wz2100-mode-totals','--property=User,Group'])
    settings=dict(line.split('=',1) for line in props.splitlines() if '=' in line)
    user=settings.get('User') or 'root';group=settings.get('Group') or pwd.getpwnam(user).pw_gid
    identity=pwd.getpwnam(user)
    unit_text=f'''[Unit]
Description=Isolated Warzone205 operator staging telemetry
After=network.target
[Service]
Type=simple
User={user}
Group={group}
ExecStart=/usr/bin/python3 -B /opt/wz2100-mode-totals/wz2100_mode_totals.py --database /var/lib/wz2100-mode-totals-qa205/counts.sqlite3 --port 8797
Restart=on-failure
UMask=0077
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/var/lib/wz2100-mode-totals-qa205
[Install]
WantedBy=multi-user.target
'''
    (stage/'staging.service').write_text(unit_text)
    manifest['stagingIdentity']={'uid':identity.pw_uid,'gid':identity.pw_gid}
    manifest['stagedCaddySHA256']=digest(stage/'Caddyfile')
    (backup/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({'prepared':True,'backup':str(backup),'stagedCaddySHA256':manifest['stagedCaddySHA256'],
        'productionChanged':False,'backupIntegrity':'ok','stagingDatabaseCreated':False}))
elif phase=='activate':
    manifest=json.loads((backup/'manifest.json').read_text());check_files(manifest)
    if digest(caddy)!=manifest['baseline']['caddySHA256']:raise RuntimeError('caddy_changed_after_prepare')
    for name,expected in manifest['baseline']['files'].items():
        if digest(service/name)!=expected:raise RuntimeError('production_changed_after_prepare')
    qa_dir.mkdir(mode=0o700);identity=manifest['stagingIdentity'];os.chown(qa_dir,identity['uid'],identity['gid'])
    for name in allowed:replace(service/name,stage/name)
    replace(unit,stage/'staging.service')
    command(['systemctl','daemon-reload'])
    command(['systemctl','restart','wz2100-mode-totals'])
    command(['systemctl','start','wz2100-mode-totals-qa205'])
    # Read-only health calls; never seed staging or production intake here.
    import time
    observations=None
    for attempt in range(20):
        try:observations={'production':health(8796),'staging':health(8797)};break
        except Exception:time.sleep(0.1)
    if observations is None:raise RuntimeError('loopback_health_failed_before_caddy_switch')
    if observations['staging']['events']!=0:raise RuntimeError('staging_not_empty')
    replace(caddy,stage/'Caddyfile');command(['systemctl','reload','caddy'])
    result={'activated':True,'backup':str(backup),'codeSHA256':{n:digest(service/n) for n in allowed},
        'caddySHA256':digest(caddy),'loopbackHealth':observations,'intakeRequestsSent':0,
        'operatorStagingSeparate':True,'publicFeedsStayOnProduction8796':True}
    (backup/'activation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
else:
    manifest=json.loads((backup/'manifest.json').read_text())
    # Once a production event has been acknowledged, retain schema3 support and
    # use a forward fix; never erase accepted events by restoring an old DB.
    with closing(sqlite3.connect('file:'+str(database)+'?mode=ro',uri=True,timeout=5)) as db:
        exists=db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='v3_events'").fetchone()
        if exists and db.execute('SELECT COUNT(*) FROM v3_events').fetchone()[0]:raise RuntimeError('accepted_production_events_require_forward_fix')
    if digest(caddy) not in {manifest['baseline']['caddySHA256'],manifest['stagedCaddySHA256']}:raise RuntimeError('later_caddy_change_preserved')
    for name in allowed:
        prior=backup/(name+'.before')
        if prior.exists():replace(service/name,prior)
        # The additive new module and all databases are retained harmlessly.
    replace(caddy,backup/'Caddyfile.before')
    command(['systemctl','stop','wz2100-mode-totals-qa205'])
    command(['systemctl','restart','wz2100-mode-totals']);command(['systemctl','reload','caddy'])
    print(json.dumps({'rolledBackCodeAndCaddy':True,'databasesRestoredOrDeleted':False,'privateStagingPreserved':True,'backup':str(backup)}))
