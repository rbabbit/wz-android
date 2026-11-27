"""Preserve complete prior source; replace only Home changes and add QA evidence.
Copy unchanged compressed ZIP records verbatim to avoid recompressing game data.
"""
import copy, hashlib, json, shutil, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = Path('C:/timerApp/releases/Warzone-2100-Android-0.99.85-War-Table-Source.zip')
OUT = Path('C:/timerApp/releases/Warzone-2100-Android-0.99.86-Home-Only-Source.zip')

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def main():
    assert not OUT.exists(), 'Preserve existing delivery'
    names = {'app/build.gradle.kts', 'design-qa.md', 'README-HOME-0.99.86.md',
        'app/src/main/java/com/rbabbit/blocknight/warzone/HomeModesView.java',
        'app/src/main/java/com/rbabbit/blocknight/warzone/GraphicsSetupView.java',
        'app/src/main/java/com/rbabbit/blocknight/warzone/MainActivity.java',
        'app/src/main/res/drawable-nodpi/home_approved_artwork.png'}
    for path in (ROOT / 'qa/home-faithful-09986').rglob('*'):
        if path.is_file() and '__pycache__' not in path.parts and path.name != 'DELIVERY.json':
            names.add(path.relative_to(ROOT).as_posix())
    manifest = {name: digest(ROOT / name) for name in sorted(names)}
    with zipfile.ZipFile(BASE) as old, BASE.open('rb') as raw, \
            zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED, compresslevel=5, allowZip64=True) as new:
        entries = sorted(old.infolist(), key=lambda item: item.header_offset)
        assert len(entries) == len({item.filename for item in entries})
        for index, entry in enumerate(entries):
            if entry.filename in names:
                continue
            end = entries[index + 1].header_offset if index + 1 < len(entries) else old.start_dir
            raw.seek(entry.header_offset)
            cloned = copy.copy(entry)
            cloned.header_offset = new.fp.tell()
            remaining = end - entry.header_offset
            while remaining:
                block = raw.read(min(4 * 1024 * 1024, remaining))
                assert block
                new.fp.write(block)
                remaining -= len(block)
            new.filelist.append(cloned)
            new.NameToInfo[cloned.filename] = cloned
            new.start_dir = new.fp.tell()
            new._didModify = True
        for name in sorted(names):
            new.write(ROOT / name, name)
        new.writestr('HOME-09986-SOURCE-MANIFEST.json', json.dumps(manifest, indent=2))
    with zipfile.ZipFile(OUT) as archive, zipfile.ZipFile(BASE) as old:
        assert len(archive.infolist()) == len({item.filename for item in archive.infolist()})
        for name, expected in manifest.items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == expected, name
        for entry in old.infolist():
            if entry.filename not in names:
                current = archive.getinfo(entry.filename)
                assert (entry.CRC, entry.file_size, entry.compress_size) == (current.CRC, current.file_size, current.compress_size)
        assert archive.testzip() is None
    result = {'source': str(OUT), 'sourceSHA256': digest(OUT),
              'sourceBytes': OUT.stat().st_size, 'overlaidFiles': len(names)}
    (ROOT / 'qa/home-faithful-09986/source-package.json').write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2), flush=True)

if __name__ == '__main__':
    main()
