from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/package-unit-visuals-source-145.py'
s=p.read_text().replace("Q=R/'work/unit-visuals-145';O=R/'vendor/native-unit-visuals-145'","Q=R/'work/unit-controls-150';O=R/'vendor/native-unit-controls-150'")
s=s.replace('releases/0.99.144-local/Warzone-2100-Android-0.99.144-Complete-Source.zip','releases/0.99.149-local/Warzone-2100-Android-0.99.149-Campaign-MP-Test-Source.zip')
s=s.replace('releases/0.99.145-local/Warzone-2100-Android-0.99.145-Unit-Size-Test-Source.zip','releases/0.99.150-local/Warzone-2100-Android-0.99.150-Unit-Controls-Test-Source.zip')
s=s.replace('README-UNIT-VISUAL-SIZE-0.99.145.md','README-UNIT-CONTROLS-0.99.150.md')
s=s.replace('names=list(dict.fromkeys(names))',"""names += ['app/src/main/assets/warzone/warzone2100-campaign-stock.wasm','app/src/main/assets/warzone/ui/unit-controls-native.js','app/src/main/assets/warzone/ui/unit-selection.js']
names += [p.relative_to(R).as_posix() for p in (R/'tools').glob('*150.py')]
names += [p.relative_to(R).as_posix() for p in Q.iterdir() if p.is_file() and p.suffix in ['.cjs','.md']]
names += [p.relative_to(R).as_posix() for p in O.rglob('build.json')]
names=list(dict.fromkeys(names))""")
s=s.replace('UNIT-VISUAL-SIZE-145-SOURCE-MANIFEST','UNIT-CONTROLS-150-SOURCE-MANIFEST')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
