from pathlib import Path
import importlib.util,json
r=Path.cwd();q=r/'work/publication-125';spec=importlib.util.spec_from_file_location('v',q/'publish-vps.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v);stage=json.loads((q/'vps-staging.json').read_text())['staging'];x=v.remote("from pathlib import Path;from hashlib import file_digest;import json,sys;p=Path(json.loads(sys.stdin.readline())['path']);print(json.dumps({'bytes':p.stat().st_size,'sha256':file_digest(p.open('rb'),'sha256').hexdigest()}))",{'path':stage+'/candidate.apk'});print(x)
