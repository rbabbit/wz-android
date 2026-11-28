from pathlib import Path
import subprocess,json,collections
r=Path.cwd();q=r/'work/publication-125'
def git(*a):return subprocess.check_output(['git',*a])
status=git('status','--porcelain=v1','-z','--untracked-files=all').split(b'\0');rows=[]
for s in status:
 if not s:continue
 p=s[3:].decode();f=r/p;rows.append({'status':s[:2].decode(),'path':p,'bytes':f.stat().st_size if f.is_file() else 0})
(q/'initial-status.json').write_text(json.dumps(rows,indent=2))
groups=collections.defaultdict(lambda:[0,0]);large=[]
for x in rows:
 g='/'.join(x['path'].split('/')[:2]);groups[g][0]+=1;groups[g][1]+=x['bytes']
 if x['bytes']>90*1024**2:large.append(x)
print(json.dumps({'groups':dict(sorted(groups.items())),'large':large},indent=2)[:10000])
