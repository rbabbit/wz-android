import sys,json,time
sys.path.insert(0,'qa/notifications-live-100');import check100 as q,fastqa as f
r=q.evaluate((q.O/'private-directory.js').read_text());print(r);q.ui.tap('REFRESH');q.ui.wait('Private',20);q.shot('07-private-mp-list');print(q.ui.labels()[-12:])
