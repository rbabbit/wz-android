from pathlib import Path
R=Path(__file__).resolve().parents[1];Q=R/'work/unit-previews-151'
def save(p,s):
 b=Q/'before'/p.relative_to(R);b.parent.mkdir(parents=True,exist_ok=True)
 if not b.exists():b.write_bytes(p.read_bytes())
 ending='\r\n' if b'\r\n'in p.read_bytes()else'\n';p.write_bytes(s.replace('\r\n','\n').replace('\n',ending).encode())
p=R/'app/src/main/assets/warzone-command-pages.js';s=p.read_text()
a=s.index('  function unitParts(d){');b=s.index('\n',a)
s=s[:a]+'  function unitParts(d){return `<div class="wt-unit-parts wt-composite-preview">${recipeArtwork(d)}</div>`;}'+s[b:]
a=s.index('  function recipeThumbnail(d){');b=s.index('  function recipeDescription(d){',a)
s=s[:a]+'''  function recipeThumbnail(d){return window.WarzoneUnitPreviews?.thumbnail?.(d)||null;}
  function recipeArtwork(d){
    const id=v=>typeof v==='string'?v:v?.id||'';
    const design={body:id(d?.body),propulsion:id(d?.propulsion),turrets:templateEquipment(d||{}).map(id).filter(Boolean)};
    return `<span class="wt-recipe-art wt-native-unit-preview" data-wz-unit-preview="${esc(JSON.stringify(design))}" role="img" aria-label="${esc(d?.fullname||d?.name||'Unit preview')}">Loading…</span>`;
  }
'''+s[b:]
s=s.replace("function templateEquipment(d){return d.turrets?.length?d.turrets.slice():d.weapons?.length?d.weapons.slice():[d.construct,d.repair,d.brain,d.ecm,d.sensor].filter(id=>id&&!/null/i.test(id)).slice(0,1);}","function templateEquipment(d){const valid=id=>id&&!/null/i.test(id)&&id!=='AutoRepair';return d.turrets?.length?d.turrets.filter(Boolean):valid(d.brain)?[d.brain]:d.weapons?.length?d.weapons.slice():[d.construct,d.repair,d.ecm,d.sensor].filter(valid).slice(0,1);}")
save(p,s)
for p in (R/'app/src/main/assets').rglob('*.html'):
 s=p.read_text()
 if '<script src="/warzone/ui/unit-selection.js"></script>'in s:
  save(p,s.replace('<script src="/warzone/ui/unit-selection.js"></script>','<script src="/warzone/ui/unit-selection.js"></script><script src="/warzone/ui/unit-previews.js"></script>',1))
p=R/'app/src/main/assets/warzone/ui/lab-commands.css';s=p.read_text()+'''
/* Whole-unit previews are native composite renders. Component chooser icons remain components. */
#wt-command-pages .wt-native-unit-preview{display:grid;place-items:center;overflow:hidden;font:12px/1.25 sans-serif;text-align:center;color:#aaa}
#wt-command-pages .wt-native-unit-preview img{display:block;width:100%;height:100%;object-fit:contain}
#wt-command-pages .wt-unit-parts.wt-composite-preview{display:block;flex:none;min-width:0}
#wt-command-pages .wt-unit-parts.wt-composite-preview>.wt-native-unit-preview{display:grid;width:100px;height:80px;max-width:100%}
#wt-command-pages .wt-design-summary .wt-unit-parts.wt-composite-preview>.wt-native-unit-preview{width:180px;height:135px;margin:0 auto}
#wt-command-pages .wt-factory-queue-list .wt-unit-parts.wt-composite-preview>.wt-native-unit-preview{width:64px;height:52px}
#wt-command-pages .wt-factory-queue-list .wt-unit-parts.wt-composite-preview img{width:100%;height:100%}
''';save(p,s)
p=R/'app/build.gradle.kts';s=p.read_text().replace('95_000_259','95_000_260').replace('0.99.150-unit-controls-test','0.99.151-native-unit-previews-test');save(p,s)
print('Whole-unit paths now request exact native previews; guessed icon mappings removed.')
