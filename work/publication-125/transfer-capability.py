from pathlib import Path
import importlib.util,json
r=Path.cwd();spec=importlib.util.spec_from_file_location('v',r/'work/publication-119/publish-vps.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
x=v.remote("import importlib.util,json;print(json.dumps({'paramiko':importlib.util.find_spec('paramiko') is not None}))",{});print(json.dumps(x));(r/'work/publication-125/vps-transfer-capability.json').write_text(json.dumps(x))
