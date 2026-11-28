from pathlib import Path
r=Path.cwd();q=r/'work/home-settings-121'
s=(r/'work/maze-crystal-fixes-120/build120.py').read_text().replace('maze-crystal-fixes-120','home-settings-121').replace('0.99.119-Rewards-Art-Footer-Feedback','0.99.120-Maze-Escort-Crystal-Fixes')
(q/'build121.py').write_text(s)
s=(r/'work/maze-crystal-fixes-120/install120.py').read_text().replace('maze-crystal-fixes-120','home-settings-121').replace('final120.apk','final121.apk');(q/'install121.py').write_text(s)
