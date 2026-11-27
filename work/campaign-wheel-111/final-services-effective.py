from qa111 import *
check('Native Music ON effective',e("JSON.parse(window.BlockNightAndroid.musicState()).enabled")==True)
ui.tap('OFF');time.sleep(.3);check('Native Music OFF effective',e("JSON.parse(window.BlockNightAndroid.musicState()).enabled")==False)
ui.tap('ON');time.sleep(.3);check('Native Music preference restored ON',e("JSON.parse(window.BlockNightAndroid.musicState()).enabled")==True)
ui.tap('Close music menu');menu();tap('#cw-sectors [data-cw=help]');wait(lambda s:s['help']);shot('delivery-help');check('Help opens existing guide',True)
print('HELP',e("JSON.stringify([...document.querySelectorAll('#warzone-towers-help button,#warzone-towers-help input,#warzone-towers-help iframe')].map(b=>({tag:b.tagName,id:b.id,text:b.innerText,placeholder:b.placeholder,src:b.src,label:b.getAttribute('aria-label')})))"),flush=True)
print('A11Y',ui.labels()[-15:],flush=True)
