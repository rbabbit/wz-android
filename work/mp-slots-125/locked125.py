from helpers125 import *
l.ev('document.getElementById("player-name").value=AndroidMultiplayer.getPlayerBaseName();true');s=l.join();check('host-locked-slot-control-disabled',s['native']['permissions']['canPosition']==False and l.ev("document.getElementById('mp-room-position').disabled"));l.ev("document.getElementById('mp-room-position').click();true");check('disabled-slot-does-not-open-popup',not l.state()['report']['slotsOpen']);check('locked-current-slot-still-readable',l.ev("document.getElementById('mp-room-position-label').textContent")=='Slot '+str(s['native']['localPosition']+1));shot('host-locked-slots');save('host-locked-confirmed',s)
l.tap('room-leave');l.ui.tap('Return');end=time.time()+15
while time.time()<end:
 try:
  if l.state()['phase']=='lobby':break
 except RuntimeError:pass
 time.sleep(.2)
else:raise RuntimeError('Browser not restored')
check('locked-room-return-restores-browser',True)
