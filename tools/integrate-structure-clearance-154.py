from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/integrate-unit-visuals-145.py'
s=p.read_text().replace('native-unit-visuals-145','native-structure-clearance-154').replace('work/unit-visuals-145','work/structure-clearance-154')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
