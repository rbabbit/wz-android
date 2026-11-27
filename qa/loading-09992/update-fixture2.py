from pathlib import Path
p=Path('qa/loading-09992/journey92.py');s=p.read_text();s=s.replace("q.ui.tap('Back');q.ui.wait('Return to',12)","q.ui.back();q.ui.wait('Return to',12)")
s=s.replace("q.ui.wait('Wave',50)","wait_game()")
pos=s.index('\ndef main():')
s=s[:pos]+'''
def wait_game():
 end=time.monotonic()+50
 while time.monotonic()<end:
  t=q.ui.tree()
  if any(n.get('content-desc')=='Players' or n.get('text')=='Back' for n in t.iter('node')):return
 raise RuntimeError('Gameplay controls did not appear')
'''+s[pos:];p.write_text(s)
