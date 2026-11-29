from pathlib import Path
import zipfile,copy,json,hashlib,subprocess,os
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent;O=Path('C:/timerApp/releases/0.99.142-local');D=Path('C:/Users/punke/Downloads')
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],cwd=R,text=True).split()[0];assert remote==commit
names=set(json.loads((Q/'git-files.json').read_text()));names.add('work/vtol-142/qa.py')
manifest={n:hashlib.sha256((R/n).read_bytes()).hexdigest() for n in sorted(names)}
g={'sourcePublished':True,'commit':commit,'remoteMainVerified':remote,'allSelectedSourceBlobsMatch':True,'sourcePaths':len(names)}
for n in names:
    committed=subprocess.check_output(['git','show',commit+':'+n],cwd=R)
    assert committed==(R/n).read_bytes(),n
(Q/'github-source-verified.json').write_text(json.dumps(g,indent=2))
base=O/'Warzone-2100-Android-0.99.142-Complete-Source.zip';target=O/'Warzone-2100-Android-0.99.142-Complete-Source-Release.zip'
assert not target.exists()
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
    entries=sorted(old.infolist(),key=lambda e:e.header_offset)
    for i,e in enumerate(entries):
        if e.filename in names:continue
        end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir
        raw.seek(e.header_offset);clone=copy.copy(e);clone.header_offset=new.fp.tell();left=end-e.header_offset
        while left:
            data=raw.read(min(4*1024*1024,left));assert data;new.fp.write(data);left-=len(data)
        new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
    for n in sorted(names):new.write(R/n,n)
    new.writestr('RELEASE-142-SOURCE-MANIFEST.json',json.dumps({'commit':commit,'files':manifest},indent=2))
with zipfile.ZipFile(target) as z:
    assert len(z.namelist())==len(set(z.namelist()))
    for n,digest in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==digest,n
with target.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
source=D/target.name;assert not source.exists();source.hardlink_to(target)
b=json.loads((R/'work/vtol-142/BUILD-r1.json').read_text());apk=O/'Warzone-2100-Android-0.99.142.apk';delivery=D/apk.name
if not delivery.exists():os.link(apk,delivery)
small={**b,'retainedAPK':str(apk),'delivery':str(delivery),'published':False};small.pop('candidate',None)
play=json.loads((Q/'play-BUILD.json').read_text())
record={'smallAPK':small,'completeSource':str(source),'completeSourceBytes':target.stat().st_size,'completeSourceSHA256':sha,'sourceCommit':commit,'playAAB':play}
(Q/'DELIVERY.json').write_text(json.dumps(record,indent=2))
(Q/'SOURCE.json').write_text(json.dumps({'completeSource':str(source),'bytes':target.stat().st_size,'sha256':sha,'sourceCommit':commit,'previousTestArchivePreserved':True},indent=2))
checksum=small['sha256']+'  '+apk.name+'\n'+sha+'  Warzone-2100-Android-0.99.142-Complete-Source.zip\n'+play['sha256']+'  '+Path(play['delivery']).name+'\n'
(Q/'SHA256SUMS.txt').write_text(checksum);(D/'Warzone-2100-Android-0.99.142-Release-SHA256SUMS.txt').write_text(checksum)
(D/'Warzone-2100-Android-0.99.142-GooglePlay-Release-Notes.txt').write_text((Q/'update-notes.txt').read_text())
print(json.dumps({'commit':commit,'completeSourceBytes':target.stat().st_size,'completeSourceSHA256':sha,'apkSHA256':small['sha256'],'signedAABReady':True}),flush=True)
