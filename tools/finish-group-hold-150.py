from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['warzone-touch-controls.js','multiplayer/mobile-controls.js']:
 p=R/'app/src/main/assets'/name;s=p.read_text()
 start=s.index('async function nativeSelectVisibleTrucks(');end=s.index('\n  }',start)+4;part=s[start:end]
 if part.count("holdCombatSelection('constructors');")!=1:raise RuntimeError('Unexpected hold helper')
 part=part.replace("holdCombatSelection('constructors');","const selectionHold=options.combatKind?'combat-group':'constructors';\n    holdCombatSelection(selectionHold);",1)
 if part.count("combatOverride === 'constructors'")+part.count("combatOverride==='constructors'")!=1:raise RuntimeError('Unexpected guard')
 part=part.replace("combatOverride === 'constructors'","combatOverride === selectionHold").replace("combatOverride==='constructors'","combatOverride===selectionHold")
 s=s[:start]+part+s[end:]
 old='return nativeSelectVisibleTrucks({combatKind:kind});'
 if s.count(old)!=1:raise RuntimeError('Unexpected group wrapper')
 s=s.replace(old,"return nativeSelectVisibleTrucks({combatKind:kind}).finally(()=>resumeCombatSelection('combat-group'));",1)
 p.write_text(s,encoding='utf-8',newline='\n')
