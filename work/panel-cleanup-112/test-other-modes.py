from qa112 import *

def discreet(selector,name):
 b=e("""(()=>{let c=document.querySelector("""+json.dumps(selector)+"""),i=c?.querySelector('img'),s=c&&window.getComputedStyle(c),r=c?.getBoundingClientRect(),ir=i?.getBoundingClientRect();return JSON.stringify({icon:i?.getAttribute('src'),width:r?.width,height:r?.height,iconWidth:ir?.width,iconHeight:ir?.height,border:s?.borderWidth,background:s?.backgroundColor,shadow:s?.boxShadow,visible:!!c?.getClientRects().length,withinViewport:!!r&&r.left>=0&&r.right<=window.innerWidth&&r.top>=0&&r.bottom<=window.innerHeight});})()""")
 check(name+' discreet chevron',b and b['visible'] and b['icon'].endswith('/caret-down.svg') and b['iconWidth']==14 and b['iconHeight']==14 and b['width']>=40 and b['height']>=40 and b['border']=='0px' and b['background']=='rgba(0, 0, 0, 0)' and b['shadow']=='none' and b['withinViewport'],b)
 (Q/(name+'.json')).write_text(json.dumps(b,indent=2));shot(name)

# Leave the normal Campaign checkpoint without changing its save.
ui.back();ui.wait('Return to main menu?');ui.tap('Return');ui.wait('Maze Escort')
ui.tap('Maze Escort');ui.tap('CONTINUE');ui.wait('Begin Escort',90);ui.tap('Begin Escort');wait(lambda s:s.get('wheel',{}).get('mode')=='maze' and not e("JSON.stringify(document.getElementById('cw-root')?.hidden)"),90)
mainwheel();tap('#cw-sectors [data-cw=menu]');wait(lambda s:s['wheel']['menu'] and s['sideMenu'])
discreet('#cw-menu .cw-panelclose','maze-game-menu')
tap_panel('#cw-menu .cw-panelclose');wait(lambda s:not s['wheel']['menu']);mainwheel();check('Shared menu chevron restores wheel input',state()['wheel']['open']);ui.back()
ui.back();ui.wait('Return to Maze Escort?');ui.tap('Return');ui.wait('SELECT MISSION');ui.back();ui.wait('Quick Game')
ui.tap('Quick Game');print('Quick Game setup labels:',json.dumps(ui.labels()[-14:]),flush=True)
