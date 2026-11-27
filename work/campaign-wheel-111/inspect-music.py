from qa111 import *
print(e("JSON.stringify({context:location.href,host:window.location.href,topMusic:window.WarzoneMusic?.enabled,childMusic:document.getElementById('warzone-game-frame')?.contentWindow.WarzoneMusic?.enabled,topState:window.BlockNightAndroid?.musicState?.(),childState:document.getElementById('warzone-game-frame')?.contentWindow.BlockNightAndroid?.musicState?.(),body:document.body.innerText.slice(-250)})"))
print(ui.labels()[-9:])
shot('music-current')
