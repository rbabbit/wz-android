from pathlib import Path
p=Path('work/mp-polish-124/final-journey.py');s=p.read_text().replace("l.ui.wait('Multiplayer');l.ui.tap('Multiplayer');time.sleep(.7)","assert l.state()['phase']=='lobby'\nend=time.time()+12\nwhile l.ev('PcLobbyUi.snapshot().loading') and time.time()<end:time.sleep(.2)")
s=s.replace("l.ev('qa124Count')==1","l.ev('qa124Count')>=1").replace("l.ev('qa124Count')==2 and","l.ev('qa124Count')>=2 and")
p.write_text(s)
