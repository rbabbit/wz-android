"""Replace only TCP socket-open code in the active MP122 isolated native link."""
from pathlib import Path
import hashlib,json,os,re,runpy,shlex,shutil,subprocess
R=Path.cwd();Q=R/'work/mp-connect-128';N=R/'vendor/native-128';cache=Path('/home/punkech/wz-mp-070')
assert os.name!='nt','Run this isolated native build in WSL'
Q.mkdir(exist_ok=True);N.mkdir(exist_ok=True)
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'));env=H['environment'](cache)
original=cache/'source/lib/netplay/tcp/netsocket.cpp';source=original.read_text();originalHash=hashlib.sha256(original.read_bytes()).hexdigest()
source=source.replace('#include <vector>','#include <vector>\n#ifdef __EMSCRIPTEN__\n#include <emscripten.h>\n#include <emscripten/threading.h>\n#include <chrono>\n#endif',1)
anchor='\tret = connect(conn->fd[SOCK_CONNECTION], addr->ai_addr, addr->ai_addrlen);'
assert source.count(anchor)==1
adaptation=r'''
#ifdef __EMSCRIPTEN__
 // The Android raw-TCP adapter is asynchronous. SOCKFS connect() only starts
 // the Java operation; it does not mean TCP is established. Wait on the main
 // runtime's socket state from this connection worker so failures can return
 // to socketOpenAny/the native endpoint fallback before any handshake is sent.
 if (ret == 0 || (ret == SOCKET_ERROR && (getSockErr() == EINPROGRESS || getSockErr() == EAGAIN || getSockErr() == EWOULDBLOCK)))
 {
  const auto begin = std::chrono::steady_clock::now();
  for (;;)
  {
   const int state = MAIN_THREAD_EM_ASM_INT({
    var s = SOCKFS.getSocket($0);
    if (!s) return -53;
    if (s.error) return -s.error;
    var p = SOCKFS.websocket_sock_ops.getPeer(s, s.daddr, s.dport);
    if (!p) return -53;
    if (p.socket.readyState === 1) return 1;
    if (p.socket.readyState >= 2) return -14;
    return 0;
   }, conn->fd[SOCK_CONNECTION]);
   if (state == 1) return conn;
   const bool expired = std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - begin).count() >= timeout;
   if (state < 0 || expired || emscripten_is_main_runtime_thread())
   {
    const int code = state < 0 ? -state : expired ? ETIMEDOUT : EINPROGRESS;
    debug(LOG_NET, "Android TCP connection not established: [%d] %s", code, strSockError(code));
    socketCloseNow(conn);
    return tl::make_unexpected(make_network_error_code(code));
   }
   emscripten_thread_sleep(10);
  }
 }
#endif
'''
source=source.replace(anchor,anchor+'\n'+adaptation,1)
dest=N/'source/lib/netplay/tcp/netsocket.cpp';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(source)
target='lib/netplay/CMakeFiles/netplay.dir/tcp/netsocket.cpp.o'
cmd=shlex.split(H['run'](['ninja','-C',str(cache/'build'),'-t','commands',target]).splitlines()[-1])
obj=N/'objects/netsocket.cpp.o';obj.parent.mkdir(exist_ok=True)
for flag,value in [('-o',str(obj)),('-MF',str(obj)+'.d'),('-MT',str(obj)),('-c',str(dest))]:cmd[cmd.index(flag)+1]=value
cmd[1:1]=['-iquote',str(original.parent)]
print('Compiling isolated TCP connection result fix',flush=True);H['execute'](cmd,cache,env,Q/'native-compile.log')
archive=cache/'build/lib/netplay/libnetplay.a';archiveHash=hashlib.sha256(archive.read_bytes()).hexdigest();replacement=N/'objects/libnetplay.a';shutil.copy2(archive,replacement)
H['execute']([str(cache/'emsdk/upstream/emscripten/emar'),'r',str(replacement),str(obj)],cache,env,Q/'native-archive.log')
record=json.loads((R/'vendor/native-122/native-build.json').read_text());link=record['isolatedCommand'].copy();assert link.count('lib/netplay/libnetplay.a')==1;link[link.index('lib/netplay/libnetplay.a')]=str(replacement)
raw=N/'raw/multiplayer';raw.mkdir(parents=True,exist_ok=True);link[link.index('-o')+1]=str(raw/'warzone2100.js')
print('Linking retained MP122 gameplay/UI objects with isolated TCP archive',flush=True);H['execute'](link,cache,env,Q/'native-link.log')
assert hashlib.sha256(original.read_bytes()).hexdigest()==originalHash and hashlib.sha256(archive.read_bytes()).hexdigest()==archiveHash
(N/'native-build.json').write_text(json.dumps(dict(variant='multiplayer',isolatedCommand=link,source=str(dest),originalTCPSourceSHA256=originalHash,originalArchiveSHA256=archiveHash,originalsUnchanged=True,retainedLink='vendor/native-122/native-build.json'),indent=2))
helper=runpy.run_path(str(R/'tools/integrate-native-runtime.py'));package=helper['package_call'];assets=R/'app/src/main/assets/multiplayer';baseline=(assets/'warzone2100.js').read_text();rawjs=(raw/'warzone2100.js').read_text();frozen=package(baseline);fresh=package(rawjs);result=rawjs[:fresh[0]]+frozen[2]+rawjs[fresh[1]:]
pattern=r'Module\["FS_createPath"\]\("[^"\\]*","[^"\\]*",true,true\);';existing=set(re.findall(pattern,result));missing=[x for x in re.findall(pattern,baseline) if x not in existing]
if missing:
 pos=list(re.finditer(pattern,result))[-1].end();result=result[:pos]+''.join(missing)+result[pos:]
gate='if(flags&32){return-2}';assert result.count(gate)==1;result=result.replace(gate,'flags&=~32;',1)
marker='preMain();readyPromiseResolve?.(Module);var noInitialRun=false;';assert result.count(marker)==1;result=result.replace(marker,'preMain();Module["onRuntimeInitialized"]?.();readyPromiseResolve?.(Module);var noInitialRun=false;',1)
worker="globalThis.assert=(v,m)=>{if(!v)throw Error(m||'Emscripten assertion failed');};if(typeof importScripts==='function')importScripts('socket-bridge.js','lobby-http.js');\n";assert baseline.startswith(worker);result=worker+result
patch=runpy.run_path(str(R/'tools/multiplayer_ipv6.py'));result=patch['patch_loader'](result);assert package(result)[2]==frozen[2]
for name,data in [('warzone2100.js',result.encode()),('warzone2100.wasm',(raw/'warzone2100.wasm').read_bytes())]:
 temp=assets/(name+'.stage128');temp.write_bytes(data);os.replace(temp,assets/name)
print('MP128 TCP fix integrated; retained frozen package index/data',flush=True)
