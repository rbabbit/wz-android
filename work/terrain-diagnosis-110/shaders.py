import json
from pathlib import Path
d=json.loads(Path('work/terrain-diagnosis-110/capture.json').read_text())
for i in [10,11]:
 for n,s in enumerate(d['diag']['programs'][i]['shaders']):Path(f'work/terrain-diagnosis-110/program{i}-{n}.glsl').write_text(s)
