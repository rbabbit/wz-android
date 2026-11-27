import subprocess,sys
from pathlib import Path
q=Path(__file__).resolve().parent
for file in ['final-research.py','return-home.py','maze-final.py']:
 print('Final APK '+file,flush=True);subprocess.run([sys.executable,str(q/file)],check=True)
