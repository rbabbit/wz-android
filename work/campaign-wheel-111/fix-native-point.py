from pathlib import Path
p=Path('work/campaign-wheel-111/movement.py');s=p.read_text();s=s.replace("worldtap(before['x']*128,before['y']*128)","worldtap((before['x']+.5)*128,(before['y']+.5)*128,2)")
s=s.replace("worldtap((before['x']+3)*128,before['y']*128,0,0)","worldtap((before['x']+3.5)*128,(before['y']+.5)*128,2,0)")
s=s[:s.index('# Patrol availability')] + """mainwheel();tap('#cw-sectors [data-cw=units]');tap('#cw-units [data-cw=all]');time.sleep(.5)
mainwheel();tap('#cw-sectors [data-cw=patrol]');armed=e("document.getElementById('warzone-game-frame').contentWindow.__kalaWarzoneTouch.report().autoFight");check('Patrol handler arms targeting for combat units',armed)
mainwheel();tap('#cw-centre');check('Wheel return clears held input',not state()['input'])
"""
p.write_text(s)
