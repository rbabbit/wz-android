import qa
print(qa.evaluate('''(()=>{const h=parent;h.AndroidBattleControls.postMessage(JSON.stringify({generation:h.androidBattleGeneration,width:h.innerWidth,height:h.innerHeight,buttons:[],scrollBounds:[]}));h.AndroidBattleControls.postMessage=()=>{};h.NativeBattleControls.apply([]);const s=h.document.createElement('style');s.textContent='[data-native-build-preview]{display:block!important}';h.document.head.append(s);return true})()'''))
qa.capture('r13-browser-control')
