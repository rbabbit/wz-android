from pathlib import Path
p=Path('qa/loading-09992/journey92.py');s=p.read_text();s=s.replace("q.ui.wait('Back',45)","q.ui.wait('SKIP WAVE',50)" if False else "q.ui.wait('Wave',50)");p.write_text(s)
