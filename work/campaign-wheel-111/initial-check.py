from qa111 import *
end=time.time()+100;skipped=False
while time.time()<end:
 try:
  s=state()
  if s and s.get('campaign',{}):
   if s['campaign'].get('worldSafe'):break
   if s['campaign'].get('video') and not skipped:
    e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;return g.__kalaWarzoneTouch.nativePressKey('Escape','Escape',27)!==false;})()");skipped=True;print('Skipped native intro with supported Escape.',flush=True)
 except Exception:pass
 time.sleep(1)
else:raise RuntimeError('Campaign did not reach native world')
(Q/'initial111.json').write_text(json.dumps(s,indent=2))
check('Campaign mode detected',s['wheel']['mode']=='campaign',s['wheel'])
check('Software renderer fallback effective',s['compatibility']['uncompressedTerrain'] and s['compression']=='textureCompression=0',s['compatibility'])
check('Top-right Save/Menu removed',s['headerActions']==[],s['headerActions'])
main=mainwheel();shot('delivery-main-wide');menu_state=menu();shot('delivery-menu-wide')
check('All five menu commands visible',[(x['key'],x['visible']) for x in menu_state['sectors']]==[(k,True) for k in ['save','queue','players','music','help']],menu_state['sectors'])
check('Menu replaces wheel at identical bounds',main['wheelRect']==menu_state['wheelRect'],[main['wheelRect'],menu_state['wheelRect']])
check('No side menu',not menu_state['sideMenu'])
(Q/'initial-menu-state.json').write_text(json.dumps(menu_state,indent=2))
