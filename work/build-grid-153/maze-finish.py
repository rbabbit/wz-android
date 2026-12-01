from checks import *
qa.tap('#cw-sectors [data-cw=build]',True);qa.wait('!parent.document.querySelector("#quick-towers-picker").hidden');grid_check('delivery-maze-reopened-phone',True)
state=save('delivery-maze-rules','({snapshot:QuickTowers.report().snapshot,tiers:Array.from(parent.document.querySelectorAll("#quick-towers-wheel button")).map(e=>({text:e.textContent,disabled:e.disabled,pressed:e.getAttribute("aria-pressed")}))})')
check('Maze locks follow its native tier and mission waves',all(t['disabled']==(i>=state['snapshot']['escort']['tier'])for i,t in enumerate(state['tiers'])),state)
qa.adb('shell','wm','size','2400x1080');qa.wait('parent.innerWidth>1200')
qa.evaluate('QuickTowers.closeCommandWheelBuild()')
print('MAZE LAYOUT AND RETURNS PASSED',flush=True)
