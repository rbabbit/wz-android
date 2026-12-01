from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[2]
def sha(p):
 b=p.read_bytes().replace(b'\0rror! (Check your logs!): %.78s\0',b'Error! (Check your logs!): %.78s\0')
 return hashlib.sha256(b).hexdigest()
maze=R/'warzone-data/src/main/assets/warzone/escort/warzone2100-towers-052.wasm'
print('Maze normalized',sha(maze))
for p in (R/'vendor').glob('*/raw/*/warzone2100.wasm'):
 if sha(p)==sha(maze):print('Maze match',p.relative_to(R))
for name in ['vendor/native-steering-114/raw/shared/steering-build.json','vendor/native-099/native-build.json','vendor/native-129/native-build.json']:
 b=json.loads((R/name).read_text());rows=b.get('links',[b]);print(name)
 for row in rows:
  cmd=row.get('isolatedCommand',[])
  print(row.get('variant'),[x for x in cmd if 'display3d.cpp.o' in x or 'component.cpp.o' in x or 'hci.cpp.o' in x],row.get('wasmSHA256'))
print('Maze loader bytes', (maze.with_suffix('.js')).stat().st_size)
