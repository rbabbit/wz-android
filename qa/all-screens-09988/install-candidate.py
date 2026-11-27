import subprocess,json,time,sys
from pathlib import Path
p=Path(__file__).resolve().parent;adb=r'C:/Users/punke/AppData/Local/Android/Sdk/platform-tools/adb.exe';start=time.monotonic();name=sys.argv[1]
def run(*args):return subprocess.run([adb,'-s','emulator-5562',*args],capture_output=True,text=True,timeout=150)
keys=['sys_storage_threshold_percentage','sys_storage_threshold_max_bytes'];before={k:run('shell','settings','get','global',k).stdout.strip() for k in keys}
try:
    run('shell','pm','trim-caches','3G')
    run('shell','settings','put','global',keys[0],'1');run('shell','settings','put','global',keys[1],'52428800')
    result=run('install','--no-incremental','-r',str(p/(name+'.apk')));print(result.stdout+result.stderr,flush=True);assert result.returncode==0
finally:
    for k,v in before.items():
        restore=run('shell','settings','delete','global',k) if v=='null' else run('shell','settings','put','global',k,v);assert restore.returncode==0
    after={k:run('shell','settings','get','global',k).stdout.strip() for k in keys};assert before==after
    (p/('storage-'+name+'.json')).write_text(json.dumps({'before':before,'restored':after,'mainDataCleared':False,'install':result.stdout+result.stderr},indent=2))
    b=json.loads((p/'test-budget.json').read_text());elapsed=time.monotonic()-start;b['usedSeconds']+=elapsed;b['stages'].append({'name':name+' install with reversible storage reserve','seconds':elapsed});(p/'test-budget.json').write_text(json.dumps(b,indent=2))
