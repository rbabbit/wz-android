"""Read-only remote metadata projection. No configuration/private rows returned."""
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess

service=Path('/opt/wz2100-mode-totals')
names=['wz2100_mode_totals.py','wz2100_match_reports.py','wz2100_public_battles.py','wz2100_stats_maps.json','wz2100_public_research.json']
files={n:{'sha256':sha256((service/n).read_bytes()).hexdigest(),'bytes':(service/n).stat().st_size,
 'mtimeUTC':datetime.fromtimestamp((service/n).stat().st_mtime,timezone.utc).isoformat()} for n in names}
props=subprocess.run(['systemctl','show','wz2100-mode-totals','--property=ActiveState,MainPID,ExecMainStartTimestamp,ExecStart'],capture_output=True,text=True,check=True).stdout
properties=dict(line.split('=',1) for line in props.splitlines() if '=' in line)
code=(service/names[0]).read_text()
caddy=Path('/etc/caddy/Caddyfile')
adapt=subprocess.run(['caddy','adapt','--config',str(caddy),'--adapter','caddyfile'],capture_output=True,text=True,check=True)
config=json.loads(adapt.stdout)
intake=[];roots=[]
def walk(value,inherited=None):
 if isinstance(value,list):
  for item in value:walk(item,inherited)
 elif isinstance(value,dict):
  match=value.get('match',inherited)
  if 'vars'==value.get('handler') and isinstance(value.get('root'),str):roots.append(value['root'])
  if value.get('handler') in {'static_response','reverse_proxy'} and match:
   text=json.dumps(match)
   if '/api/game-mode-count' in text:
    intake.append({'handler':value['handler'],'status':value.get('status_code'),
     'postCondition':'POST' in text,'networkCondition':'remote_ip' in text or 'client_ip' in text,
     'headerCondition':'header' in text,'productionBackend':any(u.get('dial')=='127.0.0.1:8796' for u in value.get('upstreams',[]))})
  for key,item in value.items():
   if key!='match':walk(item,match)
walk(config)
dbpath='/var/lib/wz2100-mode-totals/counts.sqlite3'
with closing(sqlite3.connect('file:'+dbpath+'?mode=ro',uri=True,timeout=3)) as db:
 db.execute('PRAGMA query_only=ON')
 tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
 counts={n:db.execute('SELECT COUNT(*) FROM '+n).fetchone()[0] for n in ['mode_totals','mode_sessions','match_reports','v3_events','v3_games'] if n in tables}
 storage={'sqliteVersion':sqlite3.sqlite_version,'journalMode':db.execute('PRAGMA journal_mode').fetchone()[0],
  'readOnlyQueryOnly':True,'tableCounts':counts,'schema3TablesPresent':{'v3_events','v3_games'}<=tables,
  'v2PublicEligible':db.execute('SELECT COUNT(*) FROM match_reports WHERE public_id IS NOT NULL').fetchone()[0]}
print(json.dumps({'observedAtUTC':datetime.now(timezone.utc).isoformat(),'readOnly':True,'files':files,
 'service':{'active':properties.get('ActiveState')=='active','startedAt':properties.get('ExecMainStartTimestamp'),
  'execStartUsesExpectedScript':'/opt/wz2100-mode-totals/wz2100_mode_totals.py' in properties.get('ExecStart','')},
 'caddy':{'sha256':sha256(caddy.read_bytes()).hexdigest(),'adaptPassed':True,'websiteRoots':sorted(set(roots)),
  'intakeHandlers':intake},'storage':storage,'sourceSchema3BranchPresent':('parse_v3' in code or 'store_v3' in code)}))
