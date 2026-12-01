import qa,time,json
end=time.monotonic()+40
while time.monotonic()<end:
 try:
  value=qa.evaluate("(()=>{if(typeof constructWZModuleConfig!=='function')return false;if(window.__qaCompressionControl)return true;const original=constructWZModuleConfig;constructWZModuleConfig=function(...args){const c=original.apply(this,args);c.arguments.push('--notexturecompression');return c;};if(window.Module?.arguments&&!Module.calledRun)Module.arguments.push('--notexturecompression');window.__qaCompressionControl={calledRun:Boolean(window.Module?.calledRun),at:performance.now()};return true})()")
  if value:break
 except RuntimeError:pass
 time.sleep(.2)
else:raise RuntimeError('Native config not available for single-variable control')
print('Diagnostic only: explicit native uncompressed argument',flush=True)
qa.wait('!!window.QuickTowers?.report()?.snapshot',140)
state=qa.evaluate('({args:Module.arguments,inserted:window.__qaCompressionControl,graphics:Module.blockNightGraphicsCompatibility,previews:WarzoneUnitPreviews.report().cached})')
assert '--notexturecompression'in state['args']and not state['inserted']['calledRun'],state
(qa.Q/'quick-explicit-compression-control.json').write_text(json.dumps(state,indent=2))
qa.capture('quick-explicit-compression-control')
print('Explicit argument verified before native main; inspect screenshot',flush=True)
