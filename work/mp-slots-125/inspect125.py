from pathlib import Path
import sys,json,time
sys.path.insert(0,'work/mp-room-122');import live122 as l
print(l.ev('JSON.stringify({active:PcMultiplayerSession.active,phase:PcMultiplayerSession.phase,report:PcMultiplayerSession.report(),ready:typeof PcNativeLobby})'))
