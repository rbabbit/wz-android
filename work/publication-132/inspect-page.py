from pathlib import Path
import importlib.util,json
s=importlib.util.spec_from_file_location('v',Path('work/publication-128/publish-vps.py'));v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
code=r'''
import json,re
from pathlib import Path
p=Path('/srv/wz2100/public/download/index.html');s=p.read_text()
print(json.dumps({'page':str(p),'lines':[line for line in s.splitlines() if re.search(r'apk|MB|MiB|SHA|sha256|latest.json|sourceforge|0\.99',line,re.I)]}))
'''
x=v.remote(code,{});Path('work/publication-132/website-before.json').write_text(json.dumps(x,indent=2));print(json.dumps(x,indent=2))
