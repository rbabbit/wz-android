from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/integrate-unit-controls-150.py'
s=p.read_text().replace('native-unit-controls-150','native-unit-previews-151').replace('work/unit-controls-150','work/unit-previews-151')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
