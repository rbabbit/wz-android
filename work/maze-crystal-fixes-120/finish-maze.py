from qa120 import *
# A real info control opens the native defence report; back restores Build input.
tap('#quick-towers-structures .defence-row .defence-info');wait(lambda s:bool(s.get('intelligence',{}).get('open')),12);tap('#wt-intelligence-panel .cw-panelclose');wait(lambda s:not s.get('intelligence',{}).get('open'));check('Defence report closes back to interactive picker',state()['picker'])
ui.back();wait(lambda s:not s['picker']);check('Android Back closes Maze picker',True)
tap('#cw-shortcuts [data-cw=wheel]');wait(lambda s:s['wheel']['open']);tap('#cw-sectors [data-cw=follow]');s=wait(lambda s:not s['quick']['snapshot']['escort']['following']);check('Maze camera control reaches native acknowledgement',bool(s['quick']['snapshot']['escort']['cameraNonce']))
tap('#cw-shortcuts [data-cw=wheel]');wait(lambda s:s['wheel']['open']);tap('#cw-sectors [data-cw=speed]');s=wait(lambda s:s['quick']['snapshot']['escort']['pace']==2);check('Maze speed control reaches native pace state',True)
tap('#cw-shortcuts [data-cw=wheel]');wait(lambda s:s['wheel']['open']);tap('#cw-sectors [data-cw=menu]');wait(lambda s:s['wheel']['menu']);tap('#cw-sectors [data-cw=return]');ui.wait('Return to main menu?',10);ui.tap('Return');routes.wait(lambda s:any(b['text']=='CONTINUE' for b in s['controls']),20);check('Maze menu Return restores its mission screen',True);native_tap('‹ BACK');routes.wait(lambda s:any(b['text']=='Towers' for b in s['controls']));check('Maze return restores Home input',True)
print('FOCUSED MAZE CHECKS COMPLETE',flush=True)
