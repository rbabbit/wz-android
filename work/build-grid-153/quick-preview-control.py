import qa,time,json
end=time.monotonic()+35
while time.monotonic()<end:
 try:
  value=qa.h['ev']("(()=>{if(!window.WarzoneHost||!document.getElementById('warzone-game-frame'))return false;const s=document.createElement('style');s.id='qa153-no-previews';s.textContent='#quick-towers-picker .wt-building-preview{display:none!important}';document.head.append(s);return true})()",True)
  if value:break
 except RuntimeError:pass
 time.sleep(.2)
else:raise RuntimeError('Host did not become ready for isolated preview control')
print('Diagnostic only: Quick previews hidden before native startup',flush=True)
qa.wait('!!window.QuickTowers?.report()?.snapshot',140)
state=qa.evaluate('({report:WarzoneUnitPreviews.report(),phase:QuickTowers.report().snapshot.phase,graphics:Module.blockNightGraphicsCompatibility})')
assert state['report']['cached']==0 and not state['report']['history'],state
(qa.Q/'quick-no-preview-control.json').write_text(json.dumps(state,indent=2))
qa.capture('quick-no-preview-control')
print('No native previews were requested; inspect control screenshot',flush=True)
