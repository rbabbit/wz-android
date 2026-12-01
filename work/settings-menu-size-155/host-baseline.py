from pathlib import Path
Q=Path(__file__).resolve().parent;p=Q/'host.py'
s=p.read_text().replace("root=Q/'private-host'","root=Q/'private-host-baseline'")
exec(compile(s,str(p),'exec'),{'__file__':__file__})
