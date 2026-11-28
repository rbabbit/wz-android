from pathlib import Path
R=Path.cwd();Q=R/'work/mp-slots-125';s=(R/'work/mp-polish-124/helpers124.py').read_text().replace("Q=R/'work/mp-polish-124'","Q=R/'work/mp-slots-125'");(Q/'helpers125.py').write_text(s)
