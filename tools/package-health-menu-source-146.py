from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=R/'tools/package-unit-visuals-source-145.py'
s=p.read_text().replace("Q=R/'work/unit-visuals-145';O=R/'vendor/native-unit-visuals-145'","Q=R/'work/health-menu-146';O=R/'vendor/native-health-menu-146'")
s=s.replace("base=Path('C:/timerApp/releases/0.99.144-local/Warzone-2100-Android-0.99.144-Complete-Source.zip')","base=Path('C:/timerApp/releases/0.99.145-local/Warzone-2100-Android-0.99.145-Unit-Size-Test-Source.zip')")
s=s.replace("out=Path('C:/timerApp/releases/0.99.145-local/Warzone-2100-Android-0.99.145-Unit-Size-Test-Source.zip')","out=Path('C:/timerApp/releases/0.99.146-local/Warzone-2100-Android-0.99.146-Health-Menu-Test-Source.zip')")
s=s.replace('README-UNIT-VISUAL-SIZE-0.99.145.md','README-HEALTH-MENU-0.99.146.md').replace("glob('*unit-visuals*145.py')","glob('*health-menu*146.py')")
s=s.replace("['.json','.png','.py','.log']","['.json','.png','.py','.log','.cpp']")
s=s.replace('UNIT-VISUAL-SIZE-145-SOURCE-MANIFEST','HEALTH-MENU-146-SOURCE-MANIFEST')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
