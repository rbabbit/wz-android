from pathlib import Path
import json,hashlib,os
r=Path.cwd();q=r/'work/publication-128';out=Path('C:/timerApp/releases/0.99.128-publication');d=json.loads((r/'work/mp-connect-128/DELIVERY.json').read_text())
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
source=Path(d['source']);apk=out/'Warzone-2100-Android-0.99.128.apk';complete=out/'Warzone-2100-Android-0.99.128-Complete-Source.zip'
for orig,target,expected in [(Path(d['apk']),apk,d['apkSHA256']),(source,complete,d['sourceSHA256'])]:
 assert digest(orig)==expected
 if not target.exists():os.link(orig,target)
 assert target.stat().st_size==orig.stat().st_size
parts=[]
with source.open('rb') as f:
 i=1
 while f.tell()<source.stat().st_size:
  target=out/(complete.name+'.'+str(i).zfill(3));assert not target.exists();left=min(1_990_000_000,source.stat().st_size-f.tell());h=hashlib.sha256()
  with target.open('xb') as w:
   while left:
    b=f.read(min(8*1024*1024,left));assert b;w.write(b);h.update(b);left-=len(b)
  parts.append({'name':target.name,'path':str(target),'bytes':target.stat().st_size,'sha256':h.hexdigest()});print('Prepared source part',i,flush=True);i+=1
assert len(parts)==3
# Verify the two binary parts recreate the exact tested source archive.
h=hashlib.sha256()
for a in parts:
 with Path(a['path']).open('rb') as f:
  while b:=f.read(8*1024*1024):h.update(b)
assert h.hexdigest()==d['sourceSHA256'];(q/'source-parts.json').write_text(json.dumps(parts,indent=2))
join=out/'Join-Source.ps1';lines=["$ErrorActionPreference = 'Stop'",'$folder = $PSScriptRoot',"$target = Join-Path $folder '"+complete.name+"'","if (Test-Path -LiteralPath $target) { throw 'Output already exists; nothing was overwritten.' }",'$parts = @(']
for a in parts:lines.append("  @{ Name = '"+a['name']+"'; SHA256 = '"+a['sha256']+"'; Bytes = "+str(a['bytes'])+" }")
lines += [')','foreach ($part in $parts) {','$path = Join-Path $folder $part.Name',"if ((Get-Item -LiteralPath $path).Length -ne $part.Bytes -or (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $part.SHA256) { throw 'Part verification failed.' }",'}',"$outputStream = [IO.File]::Open($target, [IO.FileMode]::CreateNew)",'try { foreach ($part in $parts) { $inputStream = [IO.File]::OpenRead((Join-Path $folder $part.Name)); try { $inputStream.CopyTo($outputStream) } finally { $inputStream.Dispose() } } } finally { $outputStream.Dispose() }',"if ((Get-Item -LiteralPath $target).Length -ne "+str(d['sourceBytes'])+" -or (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() -ne '"+d['sourceSHA256']+"') { throw 'Joined ZIP verification failed.' }","Write-Output ('Verified complete source: ' + $target)"]
join.write_text('\n'.join(lines)+'\n')
readme=out/'SOURCE-INSTRUCTIONS.txt';readme.write_text('Warzone 2100 Android0.99.128 complete source\n\nSourceForge supplies the full Complete-Source.zip. GitHub supplies the same archive as .001, .002 and .003 binary parts; download all three and Join-Source.ps1 into one folder, then run the script. It verifies part hashes/lengths, joins without overwriting an existing ZIP, and verifies the whole ZIP. Other systems may concatenate .001 then .002 then .003 as binary data.\n\nWhole ZIP bytes: '+str(d['sourceBytes'])+'\nWhole ZIP SHA256: '+d['sourceSHA256']+'\n\nActual engine/assets and retained historical source are included. Signing credentials are not included. GitHub automatic source archives may contain existing Git LFS pointers. Read README.md for changes and per-change QA limits.\n')
verification=out/'VERIFICATION-0.99.128.json';verification.write_bytes((r/'work/mp-connect-128/VERIFICATION.json').read_bytes())
def row(p):return {'name':p.name,'path':str(p),'bytes':p.stat().st_size,'sha256':digest(p)}
rows=[row(apk),*parts,row(out/'README.md'),row(readme),row(join),row(verification)];sums=out/'SHA256SUMS.txt';sums.write_text(''.join(a['sha256']+'  '+a['name']+'\n' for a in rows)+d['sourceSHA256']+'  '+complete.name+'\n');rows.append(row(sums));(q/'assets.json').write_text(json.dumps(rows,indent=2));sf=[row(apk),row(complete),row(out/'README.md'),row(readme),row(sums),row(verification)];(q/'sf-assets.json').write_text(json.dumps(sf,indent=2));print('Verified APK/source hashes and prepared',len(rows),'GitHub assets',flush=True)
