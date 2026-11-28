from pathlib import Path
import importlib.util,json,time
r=Path.cwd();q=r/'work/publication-125';spec=importlib.util.spec_from_file_location('v',q/'publish-vps.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
code='''import importlib.util,json
spec=importlib.util.spec_from_file_location('sf','/opt/wz2100-sourceforge/wz2100_sourceforge.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
print(json.dumps({'ready':m.mirror_ready('0.99.125','Warzone-2100-Android-0.99.125.apk',1020060580)}))'''
x=v.remote(code,{});(q/'sf-mirror-ready.json').write_text(json.dumps(x));print(x)
