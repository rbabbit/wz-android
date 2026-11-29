from pathlib import Path
import zipfile,hashlib,json
Q=Path(__file__).resolve().parent
base=Path('C:/timerApp/releases/0.99.140-local/Warzone-2100-Android-0.99.140-Complete-Source.zip')
target=Path('C:/timerApp/releases/0.99.142-local/Warzone-2100-Android-0.99.142-Complete-Source-Release.zip')
patch=Q/'source-delta.zip';assert not patch.exists()
def ranges(z):
    rows=sorted(z.infolist(),key=lambda e:e.header_offset)
    return {e.filename:(e.header_offset,(rows[i+1].header_offset if i+1<len(rows) else z.start_dir)-e.header_offset) for i,e in enumerate(rows)}
def digest_range(f,offset,length):
    f.seek(offset);h=hashlib.sha256()
    while length:
        data=f.read(min(4*1024*1024,length));assert data;h.update(data);length-=len(data)
    return h.digest()
with zipfile.ZipFile(base) as b,zipfile.ZipFile(target) as t,base.open('rb') as bf,target.open('rb') as tf,zipfile.ZipFile(patch,'w',zipfile.ZIP_STORED) as p:
    br=ranges(b);tr=ranges(t);parts=[];i=0
    assert min(a for a,l in tr.values())==0
    for name,(offset,length) in tr.items():
        old=br.get(name)
        if old and old[1]==length and digest_range(bf,*old)==digest_range(tf,offset,length):
            parts.append({'baseOffset':old[0],'length':length})
        else:
            blob='chunk'+str(i);i+=1;tf.seek(offset);p.writestr(blob,tf.read(length));parts.append({'blob':blob,'length':length})
    tf.seek(t.start_dir);p.writestr('central',tf.read());parts.append({'blob':'central','length':target.stat().st_size-t.start_dir})
    d=json.loads((Q/'DELIVERY.json').read_text())
    p.writestr('manifest.json',json.dumps({'parts':parts,'baseSHA256':'b578a428ee4baa6a0d8ba0b170167a8da7d8b8f46c25ea7b88d54388098630c7','targetSHA256':d['completeSourceSHA256'],'targetBytes':target.stat().st_size}))
print(json.dumps({'patchBytes':patch.stat().st_size,'unchangedSegments':len(parts)-i-1,'newSegments':i,'exactTargetSHA256':d['completeSourceSHA256']}),flush=True)
