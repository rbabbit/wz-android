from pathlib import Path
p=Path('app/src/main/assets/multiplayer/index.html');s=p.read_text().replace('/warzone/ui/icons/map-pin.svg" alt=""></button>','/warzone/ui/icons/map-trifold.svg" alt=""></button>').replace('/warzone/ui/game-controls/gear.svg','/warzone/ui/icons/gear-six.svg');p.write_text(s)
# Reuse the verified122 recipe, without touching native engines or frozen media.
p=Path('work/mp-room-122/build122.py');s=p.read_text().replace("Q = Path(__file__).resolve().parent","Q = Path(__file__).resolve().parent").replace('0.99.121-Home-Settings','0.99.123-Maze-Intelligence-Fix');Path('work/mp-polish-124/build124.py').write_text(s)
