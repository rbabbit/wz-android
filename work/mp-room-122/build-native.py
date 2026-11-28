from pathlib import Path
import runpy,json,shutil
R=Path.cwd();Q=R/'work/mp-room-122';N=R/'vendor/native-122';src=N/'source/multiplayer/src';cache=Path('/home/punkech/wz-mp-070')
shutil.copy2(cache/'source/src/mobile-room-map-preview.cpp.inc',src/'mobile-room-map-preview.cpp.inc')
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'));env=H['environment'](cache)
obj=N/'objects/multiplayer/multiint.cpp.o';obj.parent.mkdir(parents=True,exist_ok=True)
_,compile=H['compile_command'](cache,'src/multiint.cpp',src/'multiint.cpp',obj)
print('Compiling isolated room bridge',flush=True);H['execute'](compile,cache,env,Q/'native-compile.log')
record=json.loads((R/'vendor/native-099/native-build.json').read_text());cmd=next(x['isolatedCommand'] for x in record['links'] if x['variant']=='multiplayer').copy()
old='src/CMakeFiles/warzone2100.dir/multiint.cpp.o';assert cmd.count(old)==1;cmd[cmd.index(old)]=str(obj)
raw=N/'raw/multiplayer';raw.mkdir(parents=True,exist_ok=True);cmd[cmd.index('-o')+1]=str(raw/'warzone2100.js')
print('Linking with every retained099/093 object',flush=True);H['execute'](cmd,cache,env,Q/'native-link.log')
(N/'native-build.json').write_text(json.dumps({'variant':'multiplayer','compiledSource':str(src),'isolatedCommand':cmd,'retainedLink':'vendor/native-099/native-build.json','onlyReplacedObject':old},indent=2))
helper=runpy.run_path(str(R/'tools/integrate-native-runtime.py'));package=helper['package_call'];assets=R/'app/src/main/assets/multiplayer'
baseline=(assets/'warzone2100.js').read_text();rawjs=(raw/'warzone2100.js').read_text();frozen=package(baseline);fresh=package(rawjs)
result=rawjs[:fresh[0]]+frozen[2]+rawjs[fresh[1]:]
import re,os
pattern=r'Module\["FS_createPath"\]\("[^"\\]*","[^"\\]*",true,true\);'
existing=set(re.findall(pattern,result));missing=[x for x in re.findall(pattern,baseline) if x not in existing]
if missing:
 matches=list(re.finditer(pattern,result));pos=matches[-1].end();result=result[:pos]+''.join(missing)+result[pos:]
gate='if(flags&32){return-2}';assert result.count(gate)==1;result=result.replace(gate,'flags&=~32;',1)
marker='preMain();readyPromiseResolve?.(Module);var noInitialRun=false;';assert result.count(marker)==1;result=result.replace(marker,'preMain();Module["onRuntimeInitialized"]?.();readyPromiseResolve?.(Module);var noInitialRun=false;',1)
worker="globalThis.assert=(v,m)=>{if(!v)throw Error(m||'Emscripten assertion failed');};if(typeof importScripts==='function')importScripts('socket-bridge.js','lobby-http.js');\n";assert baseline.startswith(worker);result=worker+result
assert package(result)[2]==frozen[2]
for name,data in [('warzone2100.js',result.encode()),('warzone2100.wasm',(raw/'warzone2100.wasm').read_bytes())]:
 temp=assets/(name+'.stage122');temp.write_bytes(data);os.replace(temp,assets/name)
print('Native MP122 installed; frozen package index retained',flush=True)
