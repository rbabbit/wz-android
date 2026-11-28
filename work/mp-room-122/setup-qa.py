from pathlib import Path
R=Path.cwd();Q=R/'work/mp-room-122'
s=(R/'work/home-settings-121/build121.py').read_text().replace('Warzone-2100-Android-0.99.120-Maze-Escort-Crystal-Fixes-Test.apk','Warzone-2100-Android-0.99.121-Home-Settings-Test.apk').replace("'warzone-touch-controls.js'","'multiplayer/room-ui.js','multiplayer/native-ui-adapter.js','warzone-touch-controls.js'")
(Q/'build122.py').write_text(s)
s=(R/'work/home-settings-121/install121.py').read_text().replace('home-settings-121','mp-room-122').replace('final121','final122');(Q/'install122.py').write_text(s)
