from pathlib import Path
import runpy,re,json,hashlib,os
R=Path(__file__).resolve().parents[1];O=R/'vendor/native-unit-visuals-145';Q=R/'work/unit-visuals-145';A=R/'app/src/main/assets'
H=runpy.run_path(str(R/'tools/integrate-native-runtime.py'));package=H['package_call']
aliases={
 'shared':[A/'warzone'/name for name in ['warzone2100','warzone2100-campaign','warzone2100-ffa','warzone2100-challenge','warzone2100-duel']],
 'towers':[A/'warzone/warzone2100-towers-052',A/'warzone/warzone2100-survival'],
 'multiplayer':[A/'multiplayer/warzone2100'],
 'maze':[R/'warzone-data/src/main/assets/warzone/escort/warzone2100-towers-052'],
}
if (A/'warzone/warzone2100-campaign-stock.wasm').exists():
 aliases['shared']=[p for p in aliases['shared'] if p.name!='warzone2100-campaign']
directory=r'Module\["FS_createPath"\]\("[^"\\]*","[^"\\]*",true,true\);'
remote=r'var REMOTE_PACKAGE_BASE="[^"\\]+";'
stock='var out=console.log.bind(console);var err=console.error.bind(console);var wasmBinary;'
worker="globalThis.assert=(v,m)=>{if(!v)throw Error(m||'Emscripten assertion failed');};if(typeof importScripts==='function')importScripts('socket-bridge.js','lobby-http.js');\n"
rows=[]
def save(path,data):
 backup=Q/'before'/path.relative_to(R);backup.parent.mkdir(parents=True,exist_ok=True)
 if not backup.exists():backup.write_bytes(path.read_bytes())
 temp=path.with_name(path.name+'.unit-size-new');temp.write_bytes(data);os.replace(temp,path)
 rows.append({'file':path.relative_to(R).as_posix(),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
for variant,names in aliases.items():
 raw=(O/'raw'/variant/'warzone2100.js').read_text();fresh=package(raw)
 for prefix in names:
  path=prefix.with_suffix('.js');baseline=path.read_text();old=package(baseline)
  result=raw[:fresh[0]]+old[2]+raw[fresh[1]:]
  existing=set(re.findall(directory,result));missing=[x for x in re.findall(directory,baseline) if x not in existing]
  if missing:
   pos=list(re.finditer(directory,result))[-1].end();result=result[:pos]+''.join(missing)+result[pos:]
  result=re.sub(remote,lambda _:re.search(remote,baseline)[0],result,count=1)
  output=re.search(r'var out=console\.log\.bind\(console\);.*?var wasmBinary;',baseline,re.S)[0]
  if result.count(stock)!=1:raise RuntimeError('Unexpected native output hook')
  result=result.replace(stock,output,1)
  if variant=='multiplayer':
   if not baseline.startswith(worker):raise RuntimeError('Unexpected MP worker prefix')
   result=result.replace('if(flags&32){return-2}','flags&=~32;',1)
   result=result.replace('preMain();readyPromiseResolve?.(Module);var noInitialRun=false;','preMain();Module["onRuntimeInitialized"]?.();readyPromiseResolve?.(Module);var noInitialRun=false;',1)
   result=worker+runpy.run_path(str(R/'tools/multiplayer_ipv6.py'))['patch_loader'](result)
  if package(result)[2]!=old[2]:raise RuntimeError('Native data table changed')
  missingExports=H['module_exports'](baseline)-H['module_exports'](result)
  if missingExports:raise RuntimeError('Missing engine exports '+str(missingExports))
  save(path,result.encode())
 save(names[0].with_suffix('.wasm'),(O/'raw'/variant/'warzone2100.wasm').read_bytes())
quiet=runpy.run_path(str(R/'tools/quiet_engine_errors.py'))['ensure_quiet_errors'](root=R)
(Q/'INTEGRATION.json').write_text(json.dumps({'engines':rows,'quietDiagnosticsRetained':quiet,'dataPackagesChanged':False},indent=2))
print('Integrated all four engine variants; frozen data tables, output/transport hooks and exports retained.')
