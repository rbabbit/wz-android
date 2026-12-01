from pathlib import Path
import hashlib,subprocess
r=Path(__file__).resolve().parents[2]
maze=r/'warzone-data/src/main/assets/warzone/escort/warzone2100-towers-052.wasm'
size=maze.stat().st_size
expected='c620520473c9565342c0a1cdb7565f736fd64ac675dbbf59bfaa7dcab94e4765'
names=subprocess.check_output(['rg','--files','--no-ignore','C:/timerApp','-g','*.wasm','-g','!node_modules/**'],text=True).splitlines()
for name in names:
 p=Path(name)
 if not any(s in str(p).replace('\\','/') for s in ['/raw/','/native/','/build/','/original','/archive/']):continue
 if p.stat().st_size!=size:continue
 b=p.read_bytes().replace(b'\0rror! (Check your logs!): %.78s\0',b'Error! (Check your logs!): %.78s\0')
 if hashlib.sha256(b).hexdigest()==expected:print(p,flush=True)
