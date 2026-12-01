from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/integrate-unit-previews-151.py'
s=p.read_text().replace('native-unit-previews-151','native-research-152').replace('work/unit-previews-151','work/research-152')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
