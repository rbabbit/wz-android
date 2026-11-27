import check97 as q
q.ui.tap('CONTINUE');q.ui.wait('Begin escort',45);q.shot('maze-briefing6');print(q.ui.labels()[-12:],flush=True);q.ui.tap('Begin escort');q.ui.wait('Convoy 4/4',30);q.shot('maze-ready6');print(q.ui.labels()[-20:],flush=True)
