import re
from pathlib import Path
s=Path('app/src/main/assets/warzone/warzone2100.js').read_text()
print(sorted({x for x in re.findall(r'Module\["([^"]+)"\]',s) if any(t in x.lower() for t in ['speed','time','key','script','command'])}))
