import check96 as q
q.shot('journey-stall');print(q.ui.labels());print(q.adb('shell','date','-u').decode());print((q.OUT/'budget.json').read_text())
