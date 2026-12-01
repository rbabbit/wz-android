from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/integrate-research-152.py'
s=p.read_text().replace('native-research-152','native-build-grid-153').replace('work/research-152','work/build-grid-153')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
