from pathlib import Path
import importlib.util,json
r=Path.cwd();spec=importlib.util.spec_from_file_location('v',r/'work/publication-125/publish-vps.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
code='''import importlib.util,subprocess,json
p='/opt/wz2100-sourceforge/wz2100_sourceforge.py';s=importlib.util.spec_from_file_location('sf',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
p=subprocess.Popen(['ssh',*m.SSH_OPTIONS,m.SF_REMOTE,'scp -t '+m.SF_DIR],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
out,err=p.communicate(input=b'',timeout=30)
print(json.dumps({'returncode':p.returncode,'ackHex':out[:30].hex(),'stderr':err.decode()[:250]}))'''
x=v.remote(code,{});(r/'work/publication-125/sourceforge-scp-capability.json').write_text(json.dumps(x,indent=2));print(json.dumps(x))
