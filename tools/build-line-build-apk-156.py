"""Local direct-channel candidate; retain155 native engines and cached payloads."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=R/'work/audit-fixes-144/build.py'
s=p.read_text().replace('0.99.144','0.99.156').replace('95000244','95000265').replace('Audit-Fixes','Line-Build')
s=s.replace('R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent',"R=Path(__file__).resolve().parents[1];Q=R/'work/line-build-156'")
exec(compile(s,str(p),'exec'),{'__file__':__file__})
