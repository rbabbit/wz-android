from pathlib import Path
p=Path('work/mp-room-122/edit122.py');s=p.read_text()
exec(s[:s.index("for name in ['multiint.cpp'")]+s[s.index("p=A/'room-ui.js'"):])
