from qa111 import *
end=time.time()+90;skipped=False
while time.time()<end:
 try:
  s=state()
  if s and s.get('campaign',{}):
   if s['campaign'].get('worldSafe'):break
   if s['campaign'].get('video') and not skipped:e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow;g.__kalaWarzoneTouch.nativePressKey('Escape','Escape',27);return true;})()");skipped=True
 except Exception:pass
 time.sleep(.5)
else:raise RuntimeError('Final native Campaign not ready')
check('Final Campaign mode and fallback',s['wheel']['mode']=='campaign' and s['compatibility']['uncompressedTerrain'] and s['compression']=='textureCompression=0')
main=mainwheel();shot('delivery-main-wide');check('Seven Campaign main actions',[x['key'] for x in main['sectors']]==['menu','build','factory','patrol','units','combat','research'])
secondary=menu();shot('delivery-menu-wide');check('Five menu actions without Return',[x['key'] for x in secondary['sectors']]==['save','queue','players','music','help'])
check('Same wheel footprint',main['wheelRect']==secondary['wheelRect'],[main['wheelRect'],secondary['wheelRect']]);check('No duplicate header/side menu',not secondary['headerActions'] and not secondary['sideMenu'])
for i in range(3):
 tap('#cw-centre');s=wait(lambda s:s['wheel']['open'] and not s['wheel']['menu']);check('X restores main '+str(i),len(s['sectors'])==7)
 menu();ui.back();s=wait(lambda s:s['wheel']['open'] and not s['wheel']['menu']);check('Back restores main '+str(i),len(s['sectors'])==7 and not s['input']);menu()
tap('#cw-sectors [data-cw=queue]');wait(lambda s:s['panels']['page']=='queue');shot('delivery-orders');check('Orders opens existing queue',True)
tap('#wt-command-pages .cw-parent');s=wait(lambda s:s['wheel']['menu']);check('Orders parent restores menu',len(s['sectors'])==5)
tap('#cw-sectors [data-cw=players]');wait(lambda s:s['panels']['page']=='players');shot('delivery-players');check('Players opens existing panel',True)
tap('#wt-command-pages .cw-panelclose');wait(lambda s:not s['panels']['page']);menu();tap('#cw-sectors [data-cw=music]')
check('Music panel opens',e("!!document.querySelector('#wt-map-music-menu')?.getClientRects().length"));shot('delivery-music')
print(e("JSON.stringify([...document.querySelectorAll('#wt-map-music-menu button')].map(b=>({text:b.innerText,cls:b.className,label:b.getAttribute('aria-label')})))"),flush=True)
