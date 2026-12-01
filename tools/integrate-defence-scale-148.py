from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/integrate-unit-visuals-145.py'
s=p.read_text().replace("O=R/'vendor/native-unit-visuals-145'","O=R/'vendor/native-defence-scale-148'").replace("Q=R/'work/unit-visuals-145'","Q=R/'work/defence-scale-148'")
exec(compile(s,str(p),'exec'),{'__file__':__file__})
