from pathlib import Path
import zipfile,json
r=Path.cwd();q=r/'work/campaign-wheel-111';name='app/src/main/java/com/rbabbit/blocknight/warzone/CampaignSetupView.java';p=r/name
with zipfile.ZipFile(q/'before-edit-source.zip','a',zipfile.ZIP_DEFLATED) as z:assert name not in z.namelist();z.write(p,name)
f=json.loads((q/'changed-files.json').read_text());f.append(name);(q/'changed-files.json').write_text(json.dumps(f,indent=2))
s=p.read_text();old='  LinearLayout copy=scene.column(scene.label("THE PROJECT",10,true),scene.label("Recover pre-war technology and rebuild.\\n\\nFollow the story through Beta and Gamma.",12,false));';assert old in s
sections=[
('THE YEAR IS 2100.',True),
('In 2085, a catastrophic failure of the NASDA (North American Strategic Defense Agency) satellite defence system triggered a global nuclear war. Cities were destroyed, civilisation collapsed and the survivors were left to fight for what remained.',False),
('A small group of survivors discovered an abandoned underground military base and formed an organisation known as The Project.',False),
('Their objective is to recover lost technology, restore civilisation and rebuild the world.',False),
('You are a Commander of The Project.',False),
('YOUR MISSION',True),
('• Establish and expand military bases.\n• Secure oil resources to generate power.\n• Construct factories, research facilities and defensive structures.\n• Explore enemy territory and recover technological artefacts.\n• Research new weapons, armour and advanced equipment.\n• Design and manufacture your own combat vehicles.\n• Command your forces in real-time battles.\n• Defend your bases and complete strategic military operations.',False),
('Your recovered technology allows you to develop increasingly powerful tanks, cyborgs, artillery and aircraft as the campaign progresses.',False),
('THE CAMPAIGN',True),
('The Project has deployed three teams across North America.',False),
('ALPHA — Western Sector',True),
('Establish your first base in the desert wastelands of Arizona. Recover lost technology, confront hostile scavengers and build your military forces.',False),
('BETA — Eastern Sector',True),
("Enter the ruins of a once-thriving urban civilisation. Face technologically advanced enemies and fight to secure The Project's future.",False),
('GAMMA — Northern Sector',True),
("Venture into the Rocky Mountains, uncover the truth behind the Collapse and confront the greatest threat to humanity's survival.",False),
('YOU ARE IN COMMAND',True),
('Every decision matters. Manage your resources, protect experienced units, adapt your tactics and develop superior technology.',False),
('The future of civilisation depends on the success of The Project.',False),
('Good luck, Commander.',True)]
lines=['  LinearLayout copy=scene.column(scene.label("THE PROJECT",16,true));']
for text,heading in sections:lines.append('  scene.add(copy,scene.label('+json.dumps(text,ensure_ascii=False)+','+('14,true' if heading else '12,false')+'),-2);')
s=s.replace(old,'\n'.join(lines));p.write_text(s)
with (q/'SCOPE.md').open('a') as o:o.write('\nUser added Campaign setup right-panel narrative during work: full supplied THE PROJECT / YOUR MISSION / THE CAMPAIGN / YOU ARE IN COMMAND copy, NASDA expanded at first mention, readable existing Oswald styling and scrollable content. Preserve media gate and footer; include setup top-to-bottom scroll and return checks in same original one-hour cap.\n')
(q/'build-initial.log').write_bytes((q/'build.log').read_bytes())
print('Full Campaign narrative added to the existing scrollable panel.')
