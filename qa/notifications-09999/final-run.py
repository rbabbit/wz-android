import subprocess,sys
from pathlib import Path
q=Path(__file__).resolve().parent
for file in ['final-research.py','presentation.py','queue-fixtures.py','return-home.py','maze-final.py']:
 print('Checking '+file,flush=True);subprocess.run([sys.executable,str(q/file)],check=True)
