import sys,json,time
from pathlib import Path
sys.path.insert(0,'work/mp-room-122');import live122 as l
print(l.ev('JSON.stringify({name:document.getElementById("player-name").value,stored:AndroidMultiplayer.getPlayerBaseName(),status:document.getElementById("profile-status").textContent})'))
# Synchronize the invisible web profile with the saved native name as the real native Join path does.
l.ev('document.getElementById("player-name").value=AndroidMultiplayer.getPlayerBaseName();true');s=l.join();Q=Path('work/mp-slots-125');(Q/'before-native.json').write_text(json.dumps(s,indent=2));l.tap('mp-room-team');l.ui.OUT=Q;l.shot('before-android-picker');l.ui.back();print('Old Android popup reproduced')
