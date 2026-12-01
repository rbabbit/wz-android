from pathlib import Path
import json,subprocess,sys
q=Path(__file__).resolve().parent;mode=sys.argv[1]
args=['space-tier.py',mode]if mode in ['maze','quick']else['space-shared.py',mode+'-final']
result=subprocess.run([sys.executable,str(q/args[0]),*args[1:]],cwd=q.parents[1])
p=q/'FINAL-MODES.json';rows=json.loads(p.read_text())if p.exists()else{}
rows[mode]={'passed':result.returncode==0,'apkSha256':json.loads((q/'INSTALLED.json').read_text())['sha256'],'fixture':'Retained normal native session; public truck selection retried after initial startup acknowledgement timeout, no units seeded.'}
p.write_text(json.dumps(rows,indent=2));sys.exit(result.returncode)
