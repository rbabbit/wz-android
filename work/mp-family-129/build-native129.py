"""Isolated MP129 lobby objects; retain MP128 TCP/gameplay, frozen data and caches."""
from pathlib import Path
import hashlib,json,os,re,runpy,shlex,shutil
R=Path.cwd();Q=R/'work/mp-family-129';N=R/'vendor/native-129';cache=Path('/home/punkech/wz-mp-070')
assert os.name!='nt'
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'));env=H['environment'](cache)
originals={}
def read(name):
 p=cache/'source'/name;originals[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest();return p.read_text()
def replace(s,old,new,count=1):
 assert s.count(old)==count,(old[:100],s.count(old));return s.replace(old,new)
def write(name,s):
 p=N/'source'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s);return p

# Retain the existing exported ABI. Only the new screen calls the additional entry point.
h=read('lib/netplay/netlobby.h');decl=next(x for x in h.splitlines() if x.startswith('bool RequestJoinDetails('))
h=replace(h,decl,decl+'\n'+decl.replace('RequestJoinDetails(', 'RequestJoinDetailsWithFamilyTransport('));write('lib/netplay/netlobby.h',h)
s=read('lib/netplay/netlobby.cpp')
signature=next(x for x in s.splitlines() if x.startswith('bool RequestJoinDetails('))
s=replace(s,signature,signature.replace('bool RequestJoinDetails(', 'static bool RequestJoinDetailsImpl(').replace('errorResolution)', 'errorResolution, bool strictFamily)'))
s=replace(s,'\t\trequest.protocol = ipVersionToInternetProtocol(ver);','\t\trequest.protocol = ipVersionToInternetProtocol(ver);\n#ifdef __EMSCRIPTEN__\n\t\tif (strictFamily) request.setRequestHeader("X-WZ-Android-Join-Family", ver == IPVersion::IPv4 ? "4" : "6");\n#endif')
# Exactly-once aggregation: later duplicate completion cannot dispatch moved-empty results.
s=replace(s,'\tRequestJoinDetailsResults pendingResults;','\tRequestJoinDetailsResults pendingResults;\n\tbool dispatched = false;')
s=replace(s,'\t\tif (isReady())\n\t\t{\n\t\t\treadyResults','\t\tif (isReady() && !dispatched)\n\t\t{\n\t\t\tdispatched = true;\n\t\t\treadyResults')
calls='lobbyServerAddress, lobbyGameId, playerName, playerIdentity, asSpectator, resultHandler, optIpVersion, errorResolution'
wrappers='\n'+signature+'\n{ return RequestJoinDetailsImpl('+calls+', false); }\n\n'+signature.replace('RequestJoinDetails(', 'RequestJoinDetailsWithFamilyTransport(')+'\n{ return RequestJoinDetailsImpl('+calls+', true); }\n'
s=replace(s,'\n} // namespace netlobby',wrappers+'\n} // namespace netlobby');write('lib/netplay/netlobby.cpp',s)

s=read('src/screens/joiningscreen.cpp')
s=replace(s,'\tJoiningState currentJoiningState = JoiningState::AwaitingConnection;','\tJoiningState currentJoiningState = JoiningState::AwaitingConnection;\n\tbool androidFamilyFallbackAttempted = false;\n\tuint32_t lobbyJoinGeneration = 0;')
s=replace(s,'\tnetlobby::RequestJoinDetails(lobbyAddress, gameId, playerName, playerIdentity, asSpectator,','\tconst auto requestGeneration = ++lobbyJoinGeneration;\n#ifdef __EMSCRIPTEN__\n\tauto requestDetails = androidFamilyFallbackAttempted ? netlobby::RequestJoinDetailsWithFamilyTransport : netlobby::RequestJoinDetails;\n#else\n\tauto requestDetails = netlobby::RequestJoinDetails;\n#endif\n\trequestDetails(lobbyAddress, gameId, playerName, playerIdentity, asSpectator,')
s=replace(s,'[weakSelf, lobbyAddress, gameId, specificIpVersion](netlobby::JoinResult result)', '[weakSelf, lobbyAddress, gameId, specificIpVersion, requestGeneration](netlobby::JoinResult result)')
s=replace(s,'\t\tstrongSelf->handleLobbyRequestJoinResult(lobbyAddress, gameId, specificIpVersion, result);','\t\tif (strongSelf->lobbyJoinGeneration != requestGeneration || strongSelf->currentJoiningState != JoiningState::FetchingLobbyJoinInfo) return;\n\t\tstrongSelf->handleLobbyRequestJoinResult(lobbyAddress, gameId, specificIpVersion, result);')
anchor='\tconst auto& results = result.value();\n\n\tauto convertedJoinDetails'
fallback='''\tconst auto& results = result.value();
#ifdef __EMSCRIPTEN__
 // Retry only a genuinely empty successful lookup, never a denial, unsupported
 // backend, invalid endpoint/token vector or an established game TCP failure.
 if (!androidFamilyFallbackAttempted && results.errors.empty() && results.joinDetails.connections.empty()
     && results.joinDetails.joinTokens.empty())
 {
  androidFamilyFallbackAttempted = true;
  debug(LOG_INFO, "Empty lobby reply; retrying with explicit IP-family HTTPS transport");
  requestLobbyJoin(lobbyAddress, gameId, specificIpVersion);
  return;
 }
#endif

\tauto convertedJoinDetails'''
s=replace(s,anchor,fallback)
s=replace(s,'handleFailure(FailureDetails::makeFromInternalError(_("No supported connection details")));','handleFailure(FailureDetails::makeFromInternalError(results.joinDetails.connections.empty()\n\t\t\t\t? _("Lobby returned no connection addresses for this network")\n\t\t\t\t: _("Lobby returned unsupported or incomplete connection details")));')
write('src/screens/joiningscreen.cpp',s)

s=read('src/urlrequest_emscripten.cpp')
start=s.index('void wz_fetch_success(emscripten_fetch_t *fetch)\n{');end=s.index('\nvoid wz_fetch_onProgress',start)
s=s[:start]+'''// HTTP error statuses are completed responses, not DNS/TLS/socket failures.
static void wz_fetch_complete(emscripten_fetch_t *fetch, bool completedHTTP)
{
 if (!fetch) return;
 bool wasCancelled = false;
 std::shared_ptr<URLTransferRequest> retained;
 if (fetch->userData)
 {
  auto* request = static_cast<URLTransferRequest*>(fetch->userData);
  retained = request->shared_from_this();
  wasCancelled = request->wasCancelled();
  if (!wasCancelled)
  {
   const bool completeBody = fetch->dataOffset == 0 && (fetch->totalBytes == 0 || fetch->numBytes == fetch->totalBytes);
   bool accepted = completedHTTP && completeBody && fetch->numBytes <= request->maxDownloadSize();
   if (accepted && fetch->numBytes > 0 && request->hasWriteMemoryCallback())
    accepted = fetch->data != nullptr && request->writeMemoryCallback(fetch->data, fetch->numBytes, 0);
   if (accepted) request->handleRequestDone(fetch->status);
   else request->handleRequestError(0);
  }
  wzMutexLock(urlRequestMutex);
  activeURLRequests.remove(retained);
  wzMutexUnlock(urlRequestMutex);
 }
 // Preserve the existing Emscripten cancellation workaround: close already ran.
 if (!wasCancelled) emscripten_fetch_close(fetch);
}

void wz_fetch_success(emscripten_fetch_t *fetch) { wz_fetch_complete(fetch, true); }

void wz_fetch_failure(emscripten_fetch_t *fetch)
{
 const bool httpResponse = fetch && fetch->readyState == 4 && fetch->status >= 300 && fetch->status <= 599;
 wz_fetch_complete(fetch, httpResponse);
}
''' + s[end:]
write('src/urlrequest_emscripten.cpp',s)

objects={}
for name,target in [
 ('lib/netplay/netlobby.cpp','lib/netplay/CMakeFiles/netplay.dir/netlobby.cpp.o'),
 ('src/screens/joiningscreen.cpp','src/CMakeFiles/warzone2100.dir/screens/joiningscreen.cpp.o'),
 ('src/urlrequest_emscripten.cpp','src/CMakeFiles/warzone2100.dir/urlrequest_emscripten.cpp.o')]:
 command=shlex.split(H['run'](['ninja','-C',str(cache/'build'),'-t','commands',target]).splitlines()[-1])
 obj=N/'objects'/Path(name).with_suffix('.cpp.o').name;obj.parent.mkdir(parents=True,exist_ok=True)
 for flag,value in [('-o',str(obj)),('-MF',str(obj)+'.d'),('-MT',str(obj)),('-c',str(N/'source'/name))]:command[command.index(flag)+1]=value
 command[1:1]=['-I'+str(N/'source'),'-iquote',str((cache/'source'/name).parent),'-iquote',str(cache/'source/lib/netplay')]
 print('Compile '+name,flush=True);H['execute'](command,cache,env,Q/(Path(name).stem+'-compile.log'));objects[target]=obj

record=json.loads((R/'vendor/native-128/native-build.json').read_text());link=record['isolatedCommand'].copy()
archive=Path(next(x for x in link if x.endswith('/native-128/objects/libnetplay.a')));originals[str(archive)]=hashlib.sha256(archive.read_bytes()).hexdigest()
replacement=N/'objects/libnetplay.a';shutil.copy2(archive,replacement)
H['execute']([str(cache/'emsdk/upstream/emscripten/emar'),'r',str(replacement),str(objects['lib/netplay/CMakeFiles/netplay.dir/netlobby.cpp.o'])],cache,env,Q/'archive.log')
link[link.index(str(archive))]=str(replacement)
for name,obj in objects.items():
 if name.startswith('src/'):assert link.count(name)==1;link[link.index(name)]=str(obj)
raw=N/'raw/multiplayer';raw.mkdir(parents=True,exist_ok=True);link[link.index('-o')+1]=str(raw/'warzone2100.js')
print('Link MP129, preserving MP128 TCP and prior gameplay objects',flush=True);H['execute'](link,cache,env,Q/'link.log')
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in originals.items())
(N/'native-build.json').write_text(json.dumps(dict(variant='multiplayer',isolatedCommand=link,originalsUnchanged=True,retainedLink='vendor/native-128/native-build.json',originalHashes=originals),indent=2))
helper=runpy.run_path(str(R/'tools/integrate-native-runtime.py'));package=helper['package_call'];assets=R/'app/src/main/assets/multiplayer';baseline=(assets/'warzone2100.js').read_text();rawjs=(raw/'warzone2100.js').read_text();frozen=package(baseline);fresh=package(rawjs);result=rawjs[:fresh[0]]+frozen[2]+rawjs[fresh[1]:]
pattern=r'Module\["FS_createPath"\]\("[^"\\]*","[^"\\]*",true,true\);';existing=set(re.findall(pattern,result));missing=[x for x in re.findall(pattern,baseline) if x not in existing]
if missing:
 pos=list(re.finditer(pattern,result))[-1].end();result=result[:pos]+''.join(missing)+result[pos:]
gate='if(flags&32){return-2}';assert result.count(gate)==1;result=result.replace(gate,'flags&=~32;',1)
marker='preMain();readyPromiseResolve?.(Module);var noInitialRun=false;';assert result.count(marker)==1;result=result.replace(marker,'preMain();Module["onRuntimeInitialized"]?.();readyPromiseResolve?.(Module);var noInitialRun=false;',1)
worker="globalThis.assert=(v,m)=>{if(!v)throw Error(m||'Emscripten assertion failed');};if(typeof importScripts==='function')importScripts('socket-bridge.js','lobby-http.js');\n";assert baseline.startswith(worker);result=worker+result
patch=runpy.run_path(str(R/'tools/multiplayer_ipv6.py'));result=patch['patch_loader'](result);assert package(result)[2]==frozen[2]
for name,data in [('warzone2100.js',result.encode()),('warzone2100.wasm',(raw/'warzone2100.wasm').read_bytes())]:
 temp=assets/(name+'.stage129');temp.write_bytes(data);os.replace(temp,assets/name)
print('Isolated MP129 integrated, frozen data retained',flush=True)
