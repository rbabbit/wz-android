from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/build-unit-visuals-apk-145.py'
s=p.read_text().replace('0.99.145','0.99.152').replace('95000254','95000261').replace('Unit-Size','Research-UI').replace('unit-visuals-145','research-152')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
