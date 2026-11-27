from pathlib import Path
p=Path('qa/loading-09992/package92.py');s=p.read_text();s=s.replace("if e.CRC!=zlib.crc32(p.read_bytes()):assert n in names,n","crc=0\n    with p.open('rb') as f:\n     while block:=f.read(4*1024*1024):crc=zlib.crc32(block,crc)\n    if e.CRC!=crc:assert n in names,n")
p.write_text(s)
