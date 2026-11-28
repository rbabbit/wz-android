import sys,time
from pathlib import Path
sys.path.insert(0,'work/quick-services-109');import live109 as l
for i in range(8):
 try:
  v=l.evaluate(Path('work/terrain-diagnosis-110/uploads.js').read_text())
  if v:print(v);break
 except Exception as e:print(type(e).__name__)
 time.sleep(.15)
