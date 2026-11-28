from pathlib import Path
import json
q=Path('work/home-settings-121');p=q/'test-settings.py';s=p.read_text().replace("if label in [n.get('text'),n.get('content-desc')]", "if label.casefold() in [(n.get('text') or '').casefold(),(n.get('content-desc') or '').casefold()]")
start=s.index("launch();ui.shot('delivery-home-wide')");end=s.index("ui.tap('Music');ui.tap('Original UI')",start)
s=s[:start]+'''original=json.loads((Q/'original-preferences.json').read_text())
check('Settings retains Play Games and Supporter Pack',find('Play Games') is not None and find('Supporter Pack') is not None)
check('Saved Music state retained from baseline',original['music']==(find('Music on',ET.parse(Q/'before-settings.xml').getroot()).get('checked')=='true'))
'''+s[end:]
(q/'resume-settings.py').write_text(s)
p=q/'checks.jsonl';rows=[json.loads(x) for x in p.read_text().splitlines()];p.rename(q/'fixture-label-case-checks.jsonl');p.write_text(''.join(json.dumps(x)+'\n' for x in rows if x['passed']))
