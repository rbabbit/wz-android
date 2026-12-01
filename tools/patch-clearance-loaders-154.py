"""Override only the native FIFO spacing helper in memory; retained data caches stay valid."""
from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[1];Q=R/'work/structure-clearance-154';O=R/'vendor/native-structure-clearance-154'
helper=(O/'queue-model-clearance-154.js').read_text()
old='return gap < (wtcmd_buildPackability(aw)+wtcmd_buildPackability(bw)<=3?0:1);'
new=old.replace(';',' || wtcmd_modelTooClose154(a,b,aw,bw);')
hook='''{const files=["/data/mp/tests/warzone-towers-commands.js","/data/mp/multiplay/script/rules/init.js"];for(const path of files)if(FS.analyzePath(path).exists){let source=FS.readFile(path,{encoding:"utf8"});if(source.includes(OLD)){source=source.replace(OLD,NEW)+"\\n"+HELPER;FS.writeFile(path,source);}}}'''
hook=hook.replace('OLD',json.dumps(old)).replace('NEW',json.dumps(new)).replace('HELPER',json.dumps(helper))
rows=[]
for item in json.loads((Q/'INTEGRATION.json').read_text())['engines']:
 p=R/item['file']
 if p.suffix!='.js' or '/multiplayer/' in p.as_posix():continue
 s=p.read_text();anchor='preMain();'
 assert s.count(anchor)==1,p
 s=s.replace(anchor,anchor+hook,1);p.write_text(s)
 rows.append(str(p.relative_to(R)))
(Q/'QUEUE-LOADERS.json').write_text(json.dumps({'files':rows,'dataCacheChanged':False,'override':'Only wtcmd_tooClose native FIFO helper; native geometry is authoritative'},indent=2))
