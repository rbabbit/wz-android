from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/build-unit-visuals-apk-145.py'
s=p.read_text().replace('0.99.145','0.99.154').replace('95000254','95000263').replace('Unit-Size','Structure-Clearance').replace('unit-visuals-145','structure-clearance-154')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
