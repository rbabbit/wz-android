from pathlib import Path
import importlib.util,json
r=Path.cwd();spec=importlib.util.spec_from_file_location('old',r/'work/publication-119/publish-vps.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
code='''from pathlib import Path
import json,hashlib,re,shutil
p=Path('/srv/wz2100/public');f=p/'downloads/warzone/latest.json';a=f.with_name('warzone2100-andriod.apk');page=p/'download/index.html'
s=Path('/opt/wz2100-sourceforge/wz2100_sourceforge.py').read_text()
print(json.dumps({'feed':json.loads(f.read_text()),'apkBytes':a.stat().st_size,'freeBytes':shutil.disk_usage(p).free,'sfConfig':[line for line in s.splitlines() if line.startswith(('SF_PROJECT =','SF_DIR =','SF_FILES ='))],'sfLink':re.findall(r'<a[^>]*data-sourceforge-download[^>]*>',page.read_text()),'mirror':json.loads(Path('/var/lib/wz2100-sourceforge/mirror.json').read_text())}))'''
x=v.remote(code,{});(r/'work/publication-125/vps-before.json').write_text(json.dumps(x,indent=2));print(json.dumps(x,indent=2))
