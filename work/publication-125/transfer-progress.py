from pathlib import Path
import importlib.util,json
r=Path.cwd();q=r/'work/publication-125';spec=importlib.util.spec_from_file_location('v',q/'publish-vps.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v);stage=json.loads((q/'vps-staging.json').read_text())['staging'];print(v.remote("from pathlib import Path;import json,sys,time;p=Path(json.loads(sys.stdin.readline())['path']);print(json.dumps({'bytes':p.stat().st_size if p.exists() else 0,'mtime':p.stat().st_mtime if p.exists() else 0,'now':time.time()}))",{'path':stage+'/candidate.apk'}))
