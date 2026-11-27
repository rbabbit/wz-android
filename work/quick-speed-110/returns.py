import sys,time,json
from pathlib import Path
sys.path.insert(0,'work/quick-services-109');import live109 as l
sys.path.insert(0,'qa/war-table-09985');import ui
q=Path('work/quick-speed-110');ui.OUT=q
def e(s):return l.evaluate(s)
def openmenu():
 e("document.querySelector('[data-cw=wheel]').click();true")
 e("document.querySelector('[data-cw=menu]').click();true")
openmenu();ui.shot('delivery-menu-1x-wide')
ui.back();print('BACK',e("JSON.stringify(window.WarzoneCommandWheel.report())"),flush=True)
e("document.querySelector('[data-cw=menu]').click();true")
e("document.querySelector('#cw-sectors [data-cw=speed]').click();true")
time.sleep(2)
openmenu();ui.shot('delivery-menu-2x-wide')
e("document.querySelector('[data-cw=close]').click();true")
print('CLOSE',e("JSON.stringify(window.WarzoneCommandWheel.report())"),flush=True)
ui.back();ui.back();print(ui.labels(),flush=True)
