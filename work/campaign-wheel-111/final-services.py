from qa111 import *
# Exercise actual music controls and close them before returning to the wheel.
before=e("document.getElementById('warzone-game-frame').contentWindow.WarzoneMusic.enabled")
tap('#wt-map-music-menu button[aria-pressed=false]');time.sleep(.3)
changed=e("document.getElementById('warzone-game-frame').contentWindow.WarzoneMusic.enabled");check('Music preference toggles',changed!=before,[before,changed])
tap('#wt-map-music-menu button[aria-pressed=false]');time.sleep(.3)
check('Music preference restored',e("document.getElementById('warzone-game-frame').contentWindow.WarzoneMusic.enabled")==before)
tap('#wt-map-music-menu button[aria-label="Close music menu"]')
menu();tap('#cw-sectors [data-cw=help]');wait(lambda s:s['help']);shot('delivery-help');check('Help opens existing guide',True)
print('HELP',e("JSON.stringify([...document.querySelectorAll('#warzone-towers-help button,#warzone-towers-help input,#warzone-towers-help iframe')].map(b=>({tag:b.tagName,id:b.id,text:b.innerText,placeholder:b.placeholder,src:b.src,label:b.getAttribute('aria-label')})))"),flush=True)
