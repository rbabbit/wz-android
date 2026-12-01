from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/build-unit-visuals-apk-145.py'
s=p.read_text().replace('0.99.145','0.99.155').replace('95000254','95000264').replace('Unit-Size','Settings-Menu-Size').replace('unit-visuals-145','settings-menu-size-155')
s=s.replace("nativeRebuilt':True", "nativeRebuilt':False")
exec(compile(s,str(p),'exec'),{'__file__':__file__})
