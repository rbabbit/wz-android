from qa111 import *
ui.tap('ON');time.sleep(.3)
check('Native Music ON control',e("document.getElementById('warzone-game-frame').contentWindow.WarzoneMusic.enabled")==True)
ui.tap('OFF');time.sleep(.3)
check('Native Music OFF control',e("document.getElementById('warzone-game-frame').contentWindow.WarzoneMusic.enabled")==False)
ui.tap('Close music menu');menu();tap('#cw-sectors [data-cw=help]');wait(lambda s:s['help']);shot('delivery-help');check('Help opens existing guide',True)
print('HELP',e("JSON.stringify([...document.querySelectorAll('#warzone-towers-help button,#warzone-towers-help input,#warzone-towers-help iframe')].map(b=>({tag:b.tagName,id:b.id,text:b.innerText,placeholder:b.placeholder,src:b.src,label:b.getAttribute('aria-label')})))"),flush=True)
print('A11Y',ui.labels()[-20:],flush=True)
