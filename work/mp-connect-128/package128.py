from pathlib import Path
import copy,datetime,hashlib,json,os,zipfile
R=Path.cwd();Q=R/'work/mp-connect-128'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
identity=json.loads((Q/'installed-identity.json').read_text());assert identity['exactFinalAPK'] and sha(Q/'final128.apk')==identity['sha256']
rows=[json.loads(x) for x in (Q/'android-checks.jsonl').read_text().splitlines()];latest={x['name']:x for x in rows};assert all(x['passed'] for x in latest.values())
required=['ipv4-refused returns actual TCP failure before handshake timeout','ipv6-refused returns actual TCP failure before handshake timeout','cellular-ipv4-after-failure actual native waiting room accepted','cellular-ipv6-after-failure actual native waiting room accepted','Public room list still loads on emulated cellular']
assert all(latest.get(n,{}).get('passed') for n in required)
prior=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.127-IPv6-Test.apk')
with zipfile.ZipFile(prior) as a,zipfile.ZipFile(Q/'final128.apk') as b:
 old={i.filename:(i.file_size,i.CRC) for i in a.infolist() if not i.is_dir()};new={i.filename:(i.file_size,i.CRC) for i in b.infolist() if not i.is_dir()};changed=sorted(k for k in old.keys()|new.keys() if old.get(k)!=new.get(k))
 allowed={'assets/multiplayer/warzone2100.js','assets/multiplayer/warzone2100.wasm','assets/multiplayer/session.js'}
 assert set(k for k in changed if k.startswith('assets/') and not k.startswith('assets/dexopt/'))==allowed
 for n in allowed:assert b.read(n)==(R/'app/src/main'/n).read_bytes()
 assert all(old[k]==new[k] for k in old if k.endswith('.data') or k.endswith('.wasm') and k!='assets/multiplayer/warzone2100.wasm')
(Q/'integrity.json').write_text(json.dumps(dict(changedAPKEntries=changed,offlineEnginesAndAllGameDataUnchanged=True,matchedActiveLoaderAndWasm=True,retainedNativeLink='vendor/native-122/native-build.json',nativeOnlyReplacedTCPArchive=True),indent=2))
verification=dict(version='0.99.128',apkSHA256=identity['sha256'],exactAPKInstalled=True,checks=list(latest.values()),fixture='Owned5562 with real unlisted PC4.7 host. External instrumentation ::1 IPv6 TCP relay to that host, not shipped in product. Android Wi-Fi and emulated CELLULAR validated. No physical phone/real carrier available.',limits=['Actual user 4G/5G and USA Wi-Fi require their retest.','Native fallback receives actual connection failures; an official live multi-address fallback sequence was not forced with a replacement signed lobby response.','UIAutomator observer failed with exit137/Bad file descriptor after native IPv6 room acceptance. Used raw screencap and native state; product process remained live.'],previous127Limitation='A failed socket was treated as open before Android callback, causing false AwaitingInitialNetcodeHandshakeAck timeout; refused IPv4 and IPv6 now return actual TCP errors before that stage.')
(Q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))
text='''# Multiplayer TCP connection acknowledgement — 0.99.128

Local normal demo-ad test APK, code95000228. The user reported127 failing on real4G/5G with AwaitingInitialNetcodeHandshakeAck; this supersedes any implication that emulator cellular mode established carrier compatibility.

The127 fix retained a known false-handshake problem: Emscripten SOCKFS connect() starts an asynchronous Android operation and returns0 before Java TCP has connected. Native socketOpen consequently returned success and sent/awaited the initial handshake even after the actual TCP connection failed. This also prevented the existing native address fallback from receiving that connection failure.

For Emscripten only, socketOpen now waits from its connection worker for the real main-runtime SOCKFS peer OPEN or error/closed state, using the original native timeout and a cooperative worker sleep. It returns success only after Android reports open. Failure returns a native network error to the existing socketOpenAny/endpoint fallback; the socket is closed and the next native option remains authoritative. No unconditional family preference, DNS override, VPN, APN, firewall or TLS change. Non-Emscripten socket code is unchanged. The Java resolver/socket implementation, data queues and connect deadline remain; its error text includes the actual active transport. Overall connection failures retain up to two bounded Android causes, cleared at each new join.

Only netsocket.cpp was recompiled into a copy of the netplay archive. The active MP122 isolated link retains all099/093 gameplay and122 UI objects. Original native source/archive caches were hash checked unchanged. JS/WASM loader hooks, IPv4/IPv6 adaptations and frozen game-data index were retained. Offline engines, media and all game data match127.

Exact delivery APK checks: successful IPv4/IPv6 waiting-room joins and return on emulator Wi-Fi and emulated CELLULAR; IPv6 native chat echo; rejected IPv4/IPv6 ports now show TCP connection errors and Android causes instead of handshake timeout; room list loads on emulated cellular; successful joins after rejected endpoints. External QA-only IPv6 loopback relay forwards real TCP to the unlisted desktop host. No fake gameplay state or diagnostic bridge ships in the APK. One UIAutomator observer died with Bad file descriptor/exit137; raw screenshot/native-state observation replaced it without product changes. No real carrier/physical-phone or forced signed-lobby multi-address fallback test is claimed.

The user must retest the same room on their actual mobile data. If it still fails, retain the new complete error cause; it can distinguish TCP refusal/unreachability/timeout from a connected host that does not acknowledge. No promise is made that a carrier-blocked host/port can be bypassed. Prior127 APK/source and126 AAB are preserved. Local APK/complete source only, no publication, update-feed change or Google Play upload. The126 Play bundle predates127/128 fixes.
'''
name='README-MULTIPLAYER-TCP-CONNECT-0.99.128.md';(R/name).write_text(text);doc='docs/qa/MULTIPLAYER-TCP-CONNECT-0.99.128-2026-11-28.md';(R/doc).write_text(text)
heading='''## Multiplayer connection result correction — 0.99.128

User127 failed on real4G/5G with AwaitingInitialNetcodeHandshakeAck. Read README-MULTIPLAYER-TCP-CONNECT-0.99.128.md and work/mp-connect-128/VERIFICATION.json. SOCKFS connect returned before Java OPEN; isolated native128 netsocket.cpp now waits on main-runtime peer OPEN/error from its connection worker and returns failures to native fallback before handshake. Retain active128 link (MP122 plus replaced TCP archive), all gameplay/UI objects,127 IPv6 hooks and frozen data. Do not relink from old122 recipe alone. Both refused-family checks and successful Wi-Fi/emulated-CELLULAR joins passed exact128, but real carrier/USA-phone confirmation remains required. Preserve bounded per-join Android causes and transport diagnostic, prior builds/saves. No publication/Play/feed authorization.

'''
agent=R/'AGENTS.md';assert '## Multiplayer connection result correction — 0.99.128' not in agent.read_text();agent.write_text(heading+agent.read_text())
apk=Path.home()/'Downloads/Warzone-2100-Android-0.99.128-TCP-Connect-Test.apk';source=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.128-TCP-Connect-Source.zip');assert not apk.exists() and not source.exists();os.link(Q/'final128.apk',apk)
names={'AGENTS.md','app/build.gradle.kts','app/src/main/assets/multiplayer/warzone2100.js','app/src/main/assets/multiplayer/warzone2100.wasm','app/src/main/assets/multiplayer/session.js','app/src/main/java/com/rbabbit/blocknight/warzone/MultiplayerActivity.java',name,doc}
for folder in [Q,R/'vendor/native-128']:
 for p in folder.rglob('*'):
  if p.is_file() and p.suffix not in {'.apk','.idsig','.zip'}:names.add(p.relative_to(R).as_posix())
manifest={n:sha(R/n) for n in sorted(names)};base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.127-IPv6-Source.zip')
print('Packaging complete matching source with isolated TCP fix',flush=True)
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,e in enumerate(entries):
  if e.filename in names:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(e.header_offset);clone=copy.copy(e);clone.header_offset=new.fp.tell();left=end-e.header_offset
  while left:
   data=raw.read(min(4*1024*1024,left));assert data;new.fp.write(data);left-=len(data)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in sorted(names):new.write(R/n,n)
 new.writestr('TCP-CONNECT-128-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(source) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
record=dict(version='0.99.128',versionCode=95000228,apk=str(apk),apkSHA256=sha(apk),apkBytes=apk.stat().st_size,source=str(source),sourceSHA256=sha(source),sourceBytes=source.stat().st_size,completeSourcePreserved=True,normalDemoAds=True,exactAPKVerified=True,realCarrierVerified=False,published=False,recordedUTC=datetime.datetime.now(datetime.timezone.utc).isoformat())
(Q/'DELIVERY.json').write_text(json.dumps(record,indent=2));apk.with_suffix('.apk.sha256').write_text(record['apkSHA256']+'  '+apk.name+'\n');print(json.dumps(record,indent=2),flush=True)
