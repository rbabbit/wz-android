from helpers124 import *
save('final-refresh-inspect',l.ev('JSON.stringify({count:qa124Count,snapshot:PcLobbyUi.snapshot(),request:PcLobbyUi.requestState()})'));print(l.ev('JSON.stringify({count:qa124Count,loading:PcLobbyUi.snapshot().loading})'));shot('final-refresh-inspect');l.ui.tap('REFRESH');time.sleep(1);print(l.ev('JSON.stringify({count:qa124Count,loading:PcLobbyUi.snapshot().loading})'))
