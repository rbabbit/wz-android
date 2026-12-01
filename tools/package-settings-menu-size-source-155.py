"""Complete matching source, based on the preserved verified154 source archive."""
from pathlib import Path
import copy,zipfile,json,subprocess,hashlib
R=Path(__file__).resolve().parents[1];Q=R/'work/settings-menu-size-155'
output=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs')
base=output/'Warzone-2100-Android-0.99.154-Structure-Clearance-Test-Source.zip'
out=output/'Warzone-2100-Android-0.99.155-Settings-Menu-Size-Test-Source.zip'
assert not out.exists(),'Preserve existing deliveries'
names=subprocess.check_output(['git','diff','--name-only'],cwd=R,text=True).splitlines()
names+=['README-SETTINGS-MENU-SIZE-0.99.155.md','app/src/main/java/com/rbabbit/blocknight/warzone/MenuItemSettings.java','app/src/main/res/drawable/wt_caret_right.xml']
names+=['AGENTS.md','app/build.gradle.kts']
names+=['app/src/main/java/com/rbabbit/blocknight/warzone/'+n+'.java'for n in ['HomeSettingsDialog','GameLanguage','BattleControls']]
names+=[row['path']for row in json.loads((Q/'APK-SOURCE-MATCH.json').read_text())['changedAssets']]
names+=[p.relative_to(R).as_posix()for p in (R/'tools').glob('*settings*155.py')]
names+=[p.relative_to(R).as_posix()for p in Q.iterdir()if p.is_file()and p.name not in ['SOURCE.json','SOURCE-VERIFIED.json']and p.suffix in ['.json','.png','.py','.log','.md','.cjs','.css','.js']]
names=list(dict.fromkeys(n for n in names if(R/n).is_file()))
manifest={n:hashlib.sha256((R/n).read_bytes()).hexdigest()for n in names}
with zipfile.ZipFile(base)as old,base.open('rb')as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True)as new:
    entries=sorted(old.infolist(),key=lambda e:e.header_offset);last={e.filename:e.header_offset for e in entries}
    for i,e in enumerate(entries):
        if e.filename in names or last[e.filename]!=e.header_offset:continue
        end=entries[i+1].header_offset if i+1<len(entries)else old.start_dir;raw.seek(e.header_offset)
        clone=copy.copy(e);clone.header_offset=new.fp.tell();left=end-e.header_offset
        while left:
            b=raw.read(min(8*1024*1024,left));assert b,'Unexpected source archive end';new.fp.write(b);left-=len(b)
        new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
    for n in names:new.write(R/n,n)
    new.writestr('SETTINGS-MENU-SIZE-155-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
(Q/'SOURCE.json').write_text(json.dumps({'path':str(out),'bytes':out.stat().st_size,'overlaidFiles':len(names),'priorSourcePreserved':True},indent=2));print(out,out.stat().st_size)
