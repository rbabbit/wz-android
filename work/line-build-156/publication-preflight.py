from pathlib import Path
import importlib.util,json
r=Path.cwd();q=r/'work/publication-156';q.mkdir(exist_ok=True)
s=importlib.util.spec_from_file_location('v',r/'work/publication-128/publish-vps.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
code='''from pathlib import Path
import json,sys,importlib.util
folder=Path('/srv/wz2100/public/downloads/warzone');feed=json.loads((folder/'latest.json').read_text());s=importlib.util.spec_from_file_location('sf','/opt/wz2100-sourceforge/wz2100_sourceforge.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
print(json.dumps({'feed':feed,'sfProject':m.PROJECT if hasattr(m,'PROJECT') else None,'sfDirectory':m.SF_DIR,'pagePath':str(m.PAGE),'page':m.PAGE.read_text()}))'''
x=v.remote(code,{});(q/'REMOTE-BEFORE.json').write_text(json.dumps(x,indent=2));print(json.dumps({k:x[k]for k in ['feed','sfProject','sfDirectory','pagePath']}))
