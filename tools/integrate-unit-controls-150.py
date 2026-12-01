from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/integrate-unit-visuals-145.py'
s=p.read_text().replace("O=R/'vendor/native-unit-visuals-145'","O=R/'vendor/native-unit-controls-150'").replace("Q=R/'work/unit-visuals-145'","Q=R/'work/unit-controls-150'")
s=s.replace("for variant,names in aliases.items():","aliases['campaign']=[A/'warzone/warzone2100-campaign']\nfor variant,names in aliases.items():")
s=s.replace('  save(path,result.encode())',"  if variant=='campaign':result=result.replace('warzone2100.wasm','warzone2100-campaign-stock.wasm')\n  save(path,result.encode())")
s=s.replace("save(names[0].with_suffix('.wasm'),", "save((A/'warzone/warzone2100-campaign-stock.wasm') if variant=='campaign' else names[0].with_suffix('.wasm'),")
s=s.replace("quiet=runpy.run_path(str(R/'tools/quiet_engine_errors.py'))['ensure_quiet_errors'](root=R)","quietModule=runpy.run_path(str(R/'tools/quiet_engine_errors.py'));quietModule['FILES'].append('app/src/main/assets/warzone/warzone2100-campaign-stock.wasm');quiet=quietModule['ensure_quiet_errors'](root=R)")
exec(compile(s,str(p),'exec'),{'__file__':__file__})
