"""Build a local small APK with the retained direct-update signer."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=R/'work/audit-fixes-144/build.py'
s=p.read_text().replace('0.99.144-local','0.99.145-local').replace('0.99.144','0.99.145').replace('Audit-Fixes','Unit-Size').replace('95000244','95000254').replace("nativeRebuilt':False","nativeRebuilt':True")
s=s.replace('R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent',"R=Path(__file__).resolve().parents[1];Q=R/'work/unit-visuals-145'")
exec(compile(s,str(p),'exec'),{'__file__':__file__})
