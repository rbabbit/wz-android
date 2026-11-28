from helpers124 import *
r=l.ev("JSON.stringify({wheel:WarzoneCommandWheel.report(),build:[...document.querySelectorAll('#cw-sectors [data-cw=build]')].map(e=>({disabled:e.disabled,r:e.querySelector('.cw-sector-label').getBoundingClientRect().toJSON()})),doc:[innerWidth,innerHeight,devicePixelRatio],targets:[...document.querySelectorAll('#wt-open-build')].map(e=>({disabled:e.disabled,hidden:e.hidden})),commands:document.getElementById('warzone-game-frame').contentWindow.__warzoneCommands.report()})")
save('build-inspect',r);print(json.dumps(r)[:3400]);shot('build-inspect')
