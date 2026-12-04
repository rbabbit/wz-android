from pathlib import Path
import json,runpy
R=Path(__file__).resolve().parents[1];p=R/'tools/integrate-unit-visuals-145.py'
s=p.read_text().replace("O=R/'vendor/native-unit-visuals-145'","O=R/'vendor/native-unit-collision-165'").replace("Q=R/'work/unit-visuals-145'","Q=R/'work/unit-collision-165'")
s=s.replace("for variant,names in aliases.items():","aliases.pop('multiplayer')\nfor variant,names in aliases.items():")
s=s.replace('  save(path,result.encode())', '''  # Preserve the current startup/queue/runtime hooks exactly.
  a=baseline.index('preMain();');b=baseline.index('readyPromiseResolve?.(Module);',a)
  c=result.index('preMain();');d=result.index('readyPromiseResolve?.(Module);',c)
  result=result[:c]+baseline[a:b]+result[d:]
  save(path,result.encode())''')
s=s.replace('Integrated all four engine variants','Integrated three offline engine variants; Multiplayer, stock Campaign and World retained')
exec(compile(s,str(p),'exec'),{'__file__':__file__})
