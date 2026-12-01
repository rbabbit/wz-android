from pathlib import Path
R=Path(__file__).resolve().parents[2];p=R/'work/vtol-142/host.py'
s=p.read_text().replace('22122','22250').replace('Private VTOL141 T4','Private controls150 T4')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
