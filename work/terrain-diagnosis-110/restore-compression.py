import sys,time
from pathlib import Path
sys.path.insert(0,'work/quick-services-109');import live109 as l
code="""(()=>{window.__compressionRestore={state:'waiting'};let timer=setInterval(()=>{let g=document.getElementById('warzone-game-frame')?.contentWindow,m=g?.Module,fs=m?.FS;try{let p=m.WZVAL_configDirPath+'/config',s=fs.readFile(p,{encoding:'utf8'});if(!s.includes('textureCompression='))return;fs.writeFile(p,s.replace(/textureCompression=\\d+/,'textureCompression=1'));fs.syncfs(false,e=>window.__compressionRestore={state:e?'failed':'saved',error:String(e||''),called:m.calledRun});clearInterval(timer);}catch(_){}},25);return true;})()"""
for i in range(12):
 try:
  if l.evaluate(code):print('restore hook installed');break
 except Exception:pass
 time.sleep(.1)
for i in range(6):
 try:
  if l.evaluate(Path('work/terrain-diagnosis-110/uploads.js').read_text()):print('uploads installed');break
 except Exception:pass
 time.sleep(.1)
