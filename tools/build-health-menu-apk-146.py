from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=R/'tools/build-unit-visuals-apk-145.py'
s=p.read_text().replace('0.99.145','0.99.146').replace('95000254','95000255').replace('Unit-Size','Health-Menu').replace('unit-visuals-145','health-menu-146')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
