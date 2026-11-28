from pathlib import Path
import copy,datetime,hashlib,json,os,shutil,zipfile
R=Path.cwd();Q=R/'work/mp-ipv6-127';version='0.99.127'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
identity=json.loads((Q/'installed-identity.json').read_text());assert identity['exactFinalAPK'] and sha(Q/'final127.apk')==identity['sha256']
assert (Q/'final-cellular-ipv4-room.json').exists() and (Q/'final-cellular-ipv6-room.json').exists()
rows=[json.loads(x) for x in (Q/'android-checks.jsonl').read_text().splitlines()];latest={x['name']:x for x in rows}
assert all(x['passed'] for x in latest.values())
verification=dict(version=version,exactDeliveryAPKInstalled=True,apkSHA256=identity['sha256'],AndroidChecks=list(latest.values()),socketChecks=json.loads((Q/'socket-checks.json').read_text()),lobbyChecks=json.loads((Q/'lobby-checks.json').read_text()),nativeLobbyMatrixChecks=26,fixture='Owned emulator5562, real unlisted desktop4.7 host. External QA-only IPv6 ::1 TCP relay forwards to that host; shipped engine and Android raw TCP bridge perform actual room/handshake/chat. Wi-Fi and emulated CELLULAR default verified. No public-opponent games or carrier network used.',limits=['USA tester network and physical mobile-data/Wi-Fi not available; request their confirmation.','Rejected IPv6 endpoint returns via existing native handshake timeout (~10s); retry/error policy unchanged.','Initial observer fixtures called an unexported helper and inspected the wrong chat DOM ID; corrected without product changes. Initial cellular observation raced the radio switch; final checks waited for actual validated CELLULAR.'])
(Q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))
readme='''# Multiplayer IPv6 support — 0.99.127

Local normal demo-ad test APK, code95000227. No uploads or update-feed changes.

The exact error5 / Address family not supported was reproduced in the installed125 APK using an IPv6 join. Stock Emscripten SOCKFS rejected AF_INET6 before the Android bridge could connect. The Android adapter already uses real TCP sockets; IPv6 sockaddr conversion was already present.

The multiplayer loader now accepts IPv4 and IPv6 and brackets IPv6 literals in connection URLs. The raw-TCP adapter removes only the matching URL brackets before giving Android its host. IPv4 URL construction, hostname resolution, Java socket implementation, deadlines/queues, signed lobby requests, Cronet HTTPS and native connection ordering/retry policy are retained. No global IPv4/IPv6 preference, DNS override, proxy, VPN, APN, permissions or firewall changes.

The web and native lobby lists now accept TCP IPv6-only rooms as well as IPv4/dual-stack rooms. Engine-version, capacity/password checks and Hide-empty semantics remain. Source templates and both channel build wrappers retain the IPv6 adaptation; tools/multiplayer_ipv6.py fails closed if the generated loader changes unexpectedly. Run that helper after a manual multiplayer native relink before direct Gradle builds.

The exact delivery APK passed focused Android room joins and returns over IPv4 and IPv6 on emulator Wi-Fi and emulated cellular. IPv6 chat received native echo. A QA-only external instrumentation TCP relay on Android ::1 connected to the real unlisted desktop host; it is not in the delivery APK. No seeded gameplay, real carrier, physical phone or public-opponent test is claimed. Socket checks also cover expanded and IPv4-mapped IPv6, hostnames, binary payloads and close cleanup. Lobby matrices retain full/version/unsupported-transport restrictions. An unavailable IPv6 endpoint returns using the existing generic native handshake timeout (~10s); this patch does not rewrite retry/error policy.

Initial observer fixture errors (unexported helper/wrong chat element and a radio-transition observation) are retained and disclosed in verification records; they were corrected separately from product code. Prior125 APK/source and the126 Play AAB remain preserved. The126 AAB predates this fix. User must approve the exact127 test build before publication. No new Play bundle or Console upload was performed.
'''
readme_name='README-MULTIPLAYER-IPV6-0.99.127.md';(R/readme_name).write_text(readme);(R/'docs/qa/MULTIPLAYER-IPV6-0.99.127-2026-11-28.md').write_text(readme)
heading='''## Multiplayer IPv6 support — 0.99.127

User authorizes fixing IPv6 without breaking existing Wi-Fi/mobile-data connections. Read README-MULTIPLAYER-IPV6-0.99.127.md and work/mp-ipv6-127/VERIFICATION.json. Retain AF_INET/AF_INET6 SOCKFS adaptation, bracketed URL/unbracketed Android host conversion and IPv6-only lobby eligibility in web/native models. Do not force a family or change DNS/Cronet/Java sockets/native retry ordering. Both build wrappers apply tools/multiplayer_ipv6.py; run it after manual MP relinks. Exact127 owned5562 checks use a disclosed external ::1 IPv6 TCP relay to an unlisted real PC host and emulator Wi-Fi/CELLULAR; not a real USA/carrier/physical-phone test. Existing failed-endpoint handshake timeout remains. Local demo-ad APK/complete source only, no publication/Play/feed approval. Retain125 and126 artifacts/saves.

'''
p=R/'AGENTS.md'
if '## Multiplayer IPv6 support — 0.99.127' not in p.read_text():p.write_text(heading+p.read_text())
apk=Path.home()/'Downloads/Warzone-2100-Android-0.99.127-IPv6-Test.apk';source=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.127-IPv6-Source.zip')
if apk.exists():assert sha(apk)==identity['sha256']
else:os.link(Q/'final127.apk',apk)
if source.exists():source.rename(Q/'draft-before-proof-records-source127.zip')
changed=['AGENTS.md','app/build.gradle.kts','app/src/main/assets/multiplayer/warzone2100.js','app/src/main/assets/multiplayer/socket-bridge.js','app/src/main/assets/multiplayer/lobby-ui.js','app/src/main/java/com/rbabbit/blocknight/warzone/MultiplayerActivity.java','app/src/main/java/com/rbabbit/blocknight/warzone/MultiplayerLobbyModel.java','vendor/multiplayer/source/templates/socket-bridge.js','vendor/multiplayer/source/templates/lobby-ui.js','tools/multiplayer_ipv6.py','tools/build-normal-apk.py','tools/build-play-release.py',readme_name,'docs/qa/MULTIPLAYER-IPV6-0.99.127-2026-11-28.md']
for p in Q.rglob('*'):
 if not p.is_file() or p.name=='DELIVERY.json':continue
 if p.suffix in {'.py','.cjs','.java','.md','.json','.jsonl','.png','.xml'} and not any(x in p.parts for x in ['classes','model-classes','dex']):changed.append(p.relative_to(R).as_posix())
changed=sorted(set(changed));manifest={n:sha(R/n) for n in changed};base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.125-Multiplayer-Slots-Source.zip')
print('Packaging matching complete source; retaining frozen engines/media',flush=True)
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,entry in enumerate(entries):
  if entry.filename in manifest:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(entry.header_offset);clone=copy.copy(entry);clone.header_offset=new.fp.tell();left=end-entry.header_offset
  while left:
   data=raw.read(min(4*1024*1024,left));assert data;new.fp.write(data);left-=len(data)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in changed:new.write(R/n,n)
 new.writestr('IPV6-127-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(source) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
record=dict(version=version,versionCode=95000227,apk=str(apk),apkSHA256=sha(apk),apkBytes=apk.stat().st_size,source=str(source),sourceSHA256=sha(source),sourceBytes=source.stat().st_size,verification=str(Q/'VERIFICATION.json'),normalDemoAds=True,retainedSigningIdentity=True,completeSourcePreserved=True,published=False,createdUTC=datetime.datetime.now(datetime.timezone.utc).isoformat())
(Q/'DELIVERY.json').write_text(json.dumps(record,indent=2));apk.with_suffix('.apk.sha256').write_text(record['apkSHA256']+'  '+apk.name+'\n');print(json.dumps(record,indent=2),flush=True)
