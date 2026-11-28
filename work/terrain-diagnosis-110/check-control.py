from pathlib import Path
import zipfile,json
q=Path('work/terrain-diagnosis-110');normal=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.110-Quick-Speed-Test.apk')
with zipfile.ZipFile(normal) as a,zipfile.ZipFile(q/'DIAGNOSTIC-ONLY-110-no-texture-compression.apk') as b:
 old={i.filename:(i.CRC,i.file_size) for i in a.infolist()};changed=[i.filename for i in b.infolist() if old.get(i.filename)!=(i.CRC,i.file_size)]
 print(changed)
 assert b.read('assets/warzone/index.html').count(b'--notexturecompression')==a.read('assets/warzone/index.html').count(b'--notexturecompression')+1
assert Path('app/src/main/assets/warzone/index.html').read_bytes()==(q/'index-before.html').read_bytes()
(q/'control-diff.json').write_text(json.dumps(changed,indent=2))
