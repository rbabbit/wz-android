from pathlib import Path
import importlib.util,json
R=Path.cwd();Q=R/'work/direct-data-130'
s=importlib.util.spec_from_file_location('m',R/'work/mp-family-129/check-android.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
m.Q=Q;m.IDENTITY=json.loads((Q/'small-BUILD.json').read_text());m.l.ui.OUT=Q
m.l.ui.wait('Multiplayer',20);m.l.ui.tap('Multiplayer')
m.public('small-wave-verified',waitFiles=True)
