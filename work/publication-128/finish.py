"""Finish the already authorized uploads, then push their publication records."""
from pathlib import Path
import subprocess,sys,time
q=Path('work/publication-128');start=time.monotonic();reported=0
while not (q/'github-published.json').exists():
 if time.monotonic()-start>3600:raise RuntimeError('GitHub upload marker did not arrive; stopped without retrying transfers')
 if time.monotonic()-reported>=60:print('Waiting for existing GitHub source upload; no tests running.',flush=True);reported=time.monotonic()
 time.sleep(10)
subprocess.run([sys.executable,str(q/'complete-sourceforge.py')],check=True)
subprocess.run([sys.executable,str(q/'commit-publication.py')],check=True)
print('AUTHORIZED PUBLICATION COMPLETE',flush=True)
