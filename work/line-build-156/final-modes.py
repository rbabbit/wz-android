from pathlib import Path
import subprocess,sys
q=Path(__file__).resolve().parent
for args in [['run-mode.py','ffa','--launch-only'],['ffa_check.py'],['compact-check.py'],['input-check.py'],['run-mode.py','quick','--launch-only'],['tier-check.py','quick'],['run-mode.py','maze','--launch-only'],['maze-final.py']]:
 subprocess.run([sys.executable,str(q/args[0]),*args[1:]],check=True,cwd=q.parents[1])
