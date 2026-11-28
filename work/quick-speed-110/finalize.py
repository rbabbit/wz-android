from pathlib import Path
import json,zipfile,copy,hashlib
r=Path.cwd();q=r/'work/quick-speed-110';p=r/'README-QUICK-SPEED-0.99.110.md'
s=p.read_text().replace('An initial save did not appear in the list; second save returned success and needs list confirmation recorded separately.', 'An initial save did not appear in the list; the second save returned success and its Greenhaven / Level1 / Wave1 entry with LOAD and DELETE was confirmed in Saved Games (delivery-save-confirmed.png).')
p.write_text(s)
v={'installedAPK_SHA256':'a3ef74d878b484f10feaddf1ce685ab04d09235305a8ee3b70baea331cc8ecc8','timing':json.loads((q/'rates.json').read_text()),'saveListed':True,'musicPanelOpened':True,'backAndXRestoreMainWheel':True,'visualTerrain':'Black before changes on109 and on110 with WebView159/158; units render later; full visual movement unverified','audioPlaybackAudiblyVerified':False,'seededGameplay':False}
(q/'VERIFICATION.json').write_text(json.dumps(v,indent=2))
out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.110-Quick-Speed-Source.zip');temp=out.with_suffix('.finalizing.zip')
updates=[p.relative_to(r).as_posix(),(q/'VERIFICATION.json').relative_to(r).as_posix()]
with zipfile.ZipFile(out) as old,out.open('rb') as raw,zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 manifest=json.loads(old.read('QUICK-SPEED-110-SOURCE-MANIFEST.json'))
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,entry in enumerate(entries):
  if entry.filename in updates+['QUICK-SPEED-110-SOURCE-MANIFEST.json']:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir
  raw.seek(entry.header_offset);clone=copy.copy(entry);clone.header_offset=new.fp.tell();left=end-entry.header_offset
  while left:
   b=raw.read(min(4*1024*1024,left));assert b;new.fp.write(b);left-=len(b)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for f in updates:new.write(r/f,f);manifest[f]=hashlib.sha256((r/f).read_bytes()).hexdigest()
 new.writestr('QUICK-SPEED-110-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(temp) as z:
 for f,d in manifest.items():assert hashlib.sha256(z.read(f)).hexdigest()==d
 assert len(z.namelist())==len(set(z.namelist()))
temp.replace(out)
with out.open('rb') as f:sourcehash=hashlib.file_digest(f,'sha256').hexdigest()
for f in [q/'DELIVERY.json',Path('C:/timerApp/releases/0.99.110-quick-speed/DELIVERY.json')]:
 d=json.loads(f.read_text());d['sourceSHA256']=sourcehash;d['saveListed']=True;f.write_text(json.dumps(d,indent=2))
print(sourcehash)
