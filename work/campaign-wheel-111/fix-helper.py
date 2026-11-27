from pathlib import Path
p=Path('work/campaign-wheel-111/qa111.py');s=p.read_text().replace('w:innerWidth,h:innerHeight','w:window.innerWidth,h:window.innerHeight');p.write_text(s)
