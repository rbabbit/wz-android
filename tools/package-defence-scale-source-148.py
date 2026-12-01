from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/package-unit-visuals-source-145.py'
s=p.read_text().replace("Q=R/'work/unit-visuals-145';O=R/'vendor/native-unit-visuals-145'","Q=R/'work/defence-scale-148';O=R/'vendor/native-defence-scale-148'")
s=s.replace("base=Path('C:/timerApp/releases/0.99.144-local/Warzone-2100-Android-0.99.144-Complete-Source.zip')","base=Path('C:/timerApp/releases/0.99.146-local/Warzone-2100-Android-0.99.146-Health-Menu-Test-Source.zip')")
s=s.replace("out=Path('C:/timerApp/releases/0.99.145-local/Warzone-2100-Android-0.99.145-Unit-Size-Test-Source.zip')","out=Path('C:/timerApp/releases/0.99.148-local/Warzone-2100-Android-0.99.148-Defences-2x-Test-Source.zip')")
s=s.replace('README-UNIT-VISUAL-SIZE-0.99.145.md','README-DEFENCES-2X-0.99.148.md').replace("glob('*unit-visuals*145.py')","glob('*defence-scale*148.py')")
s=s.replace('names=list(dict.fromkeys(names))',"names += [p.relative_to(R).as_posix() for p in (R/'vendor/native-zoom-8500-147').rglob('*') if p.is_file() and p.suffix in ['.cpp','.h','.json']]\nnames += [p.relative_to(R).as_posix() for p in (R/'tools').glob('*zoom*147.py')]\nnames=list(dict.fromkeys(names))")
s=s.replace('UNIT-VISUAL-SIZE-145-SOURCE-MANIFEST','DEFENCES-148-SOURCE-MANIFEST')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
