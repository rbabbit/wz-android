from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/build-unit-visuals-apk-145.py'
s=p.read_text().replace('0.99.145','0.99.149').replace('95000254','95000258').replace('Unit-Size','Campaign-MP').replace('unit-visuals-145','campaign-mp-scale-149')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
