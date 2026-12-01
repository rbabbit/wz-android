from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/build-unit-visuals-apk-145.py'
s=p.read_text().replace('0.99.145','0.99.148').replace('95000254','95000257').replace('Unit-Size','Defences-2x').replace('unit-visuals-145','defence-scale-148')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
