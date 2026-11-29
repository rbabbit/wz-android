from pathlib import Path
import importlib.util,json
s=importlib.util.spec_from_file_location('v',Path('work/publication-128/publish-vps.py'));v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
code=r'''
import ast,json
from pathlib import Path
s=Path('/opt/wz2100-sourceforge/wz2100_sourceforge.py').read_text();t=ast.parse(s)
print(json.dumps({n.name:ast.get_source_segment(s,n) for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ['release_lock','record']}))
'''
for k,val in v.remote(code,{}).items():print(k+'\n'+val)
