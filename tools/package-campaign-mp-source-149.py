from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/package-unit-visuals-source-145.py'
s=p.read_text().replace("Q=R/'work/unit-visuals-145';O=R/'vendor/native-unit-visuals-145'","Q=R/'work/campaign-mp-scale-149';O=R/'vendor/native-defence-scale-148'")
s=s.replace('releases/0.99.144-local/Warzone-2100-Android-0.99.144-Complete-Source.zip','releases/0.99.146-local/Warzone-2100-Android-0.99.146-Health-Menu-Test-Source.zip')
s=s.replace('releases/0.99.145-local/Warzone-2100-Android-0.99.145-Unit-Size-Test-Source.zip','releases/0.99.149-local/Warzone-2100-Android-0.99.149-Campaign-MP-Test-Source.zip')
s=s.replace('README-UNIT-VISUAL-SIZE-0.99.145.md','README-CAMPAIGN-MP-0.99.149.md')
s=s.replace('names=list(dict.fromkeys(names))',"""names += ['app/src/main/assets/warzone/warzone2100-campaign-stock.wasm']
names += [p.relative_to(R).as_posix() for p in (R/'tools').glob('*.py') if any(t in p.name for t in ['147','148','149'])]
names += [p.relative_to(R).as_posix() for p in (R/'vendor/native-zoom-8500-147').rglob('*') if p.is_file() and p.suffix in ['.cpp','.h','.json']]
names=list(dict.fromkeys(names))""")
s=s.replace('UNIT-VISUAL-SIZE-145-SOURCE-MANIFEST','CAMPAIGN-MP-149-SOURCE-MANIFEST')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
