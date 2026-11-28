from pathlib import Path
import copy,hashlib,json,shutil,zipfile,datetime,zlib
R=Path.cwd();Q=R/'work/mp-room-122'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
identity=json.loads((Q/'installed-identity.json').read_text());integrity=json.loads((Q/'integrity.json').read_text());apk_source=Q/'final122.apk'
assert sha(apk_source)==identity['sha256']==integrity['exactAPK_SHA256']
cutoff=(Q/'installed-identity.json').stat().st_mtime
history=[json.loads(x) for x in (Q/'checks.jsonl').read_text().splitlines() if x.strip()]
latest={}
for row in history:
 if datetime.datetime.fromisoformat(row['utc']).timestamp()>=cutoff:latest[row['name']]=row
required=['native-room-ready','host-confirmed-team-B','host-confirmed-position-move-and-team-swap','native-ready-confirmed','native-unready-confirmed','top-composer-and-send-visible-with-keyboard','typed-chat-native-echo-and-draft-cleared','keyboard-back-keeps-room-and-draft','draft-retained-on-chat-reopen','IME-Enter-native-send','quick-request-native-message','quick-notices-native-catalog','quick-reactions-native-catalog-scroll','roster-collapses','roster-expands','actual-map-preview','map-back-keeps-room','host-options-visible','background-stable-during-controls','native-rejects-invalid-position','native-rejects-invalid-team','native-rejects-invalid-quickchat','native-rejects-invalid-chat','spectator-native-state-and-ready-disabled','play-native-host-confirmed','all-five-original-artworks-decode','long-map-and-player-names-ellipsis-capacity-preserved','blind-presentation-hides-other-names-keeps-native-full-ready-count','compact-phone-no-horizontal-overflow','compact-controls-touch-scroll','normal-phone-layout-restored','quick-chat-reactions-direct-touch-scroll','quick-chat-back-keeps-room','stay-preserves-native-room','room-reentry-1','room-reentry-2','room-reentry-3','background-no-immediate-repeat-1','background-no-immediate-repeat-2','background-no-immediate-repeat-3','return-restores-native-room-list','host-chat-rule-reflected-in-composer','native-chat-rule-enforced','native-quick-chat-works-with-free-chat-disabled','host-locked-team-and-slot-controls-disabled','native-enforces-host-team-and-slot-locks']
assert all(n in latest and latest[n]['passed'] for n in required),[n for n in required if n not in latest or not latest[n]['passed']]
assert all(row['passed'] for row in latest.values()),[r for r in latest.values() if not r['passed']]
base=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.121-Home-Settings-Source.zip')
assert sha(base)=='d074f1f3b3a1b04101a1106671aea0ea9b471941c5a67c2e43ae6f431e55d5c7'
with zipfile.ZipFile(base) as z:
 java=[p for p in (R/'app/src/main/java').rglob('*.java')]
 assert all(z.getinfo(p.relative_to(R).as_posix()).CRC==zlib.crc32(p.read_bytes()) for p in java)
integrity['allJavaSourcesUnchangedFrom121']=True;integrity['javaFilesCompared']=len(java);(Q/'integrity.json').write_text(json.dumps(integrity,indent=2))
limits=['Private stock desktop host and Android emulator; no public-room joining/messaging, two physical human devices, large map/mod transfers, long matches or broad unrelated gameplay regression.','Long-name and blind presentation were disclosed temporary UI-only snapshots; no claim of an actual network blind-room test.','Physical-phone speaker output was not tested; input/press feedback and successful sound playback callbacks were observed on the emulator.']
verification={'version':'0.99.122','versionCode':95000222,'exactInstalledAPK_SHA256':identity['sha256'],'focusedChecksStoppedUTC':'2026-11-28T15:43:07Z','latestAuthorization':'User explicitly authorized finishing after the original one-hour limit and subsequent15min extension were reported incomplete.','checkCount':len(latest),'checks':list(latest.values()),'fixture':identity['fixture'],'integrity':integrity,'remainingUnverified':limits,'publication':False,'originalOwnedDisksAndSavedStatesPreserved':True,'appAndPrivateHostStopped':True,'historicalFailures':'Earlier artifacts and fixture issues remain in checks.jsonl. On the delivery artifact the long-name probe initially inspected an unmodified bot row; the fixture was corrected and the final check passed.'}
(Q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2));(Q/'checks.final.json').write_text(json.dumps(list(latest.values()),indent=2))
names=set(json.loads((Q/'baseline-files.json').read_text()))
names.update(['AGENTS.md','README-MULTIPLAYER-ROOM-0.99.122.md','docs/qa/MULTIPLAYER-ROOM-0.99.122-2026-11-28.md'])
for folder in [R/'vendor/native-122',R/'app/src/main/assets/multiplayer/room-art']:
 for p in folder.rglob('*'):
  if p.is_file():names.add(p.relative_to(R).as_posix())
for p in Q.rglob('*'):
 if p.is_file() and not any(x in p.parts for x in ['__pycache__','configdir','classes','dex']) and p.suffix in {'.py','.java','.xml','.json','.jsonl','.md','.png'} and p.name not in {'VERIFICATION-INCOMPLETE.json','pid.json','current.json','preflight.json'}:
  names.add(p.relative_to(R).as_posix())
# Curated native host evidence; never include the host identity/config directory.
lines=(Q/'stderr.log').read_text(errors='replace').splitlines();proof=[line for line in lines if any(word in line for word in ['recvTeamRequest','recvPositionRequest','Swapping positions','hostChatPermissions','cmdInterfaceThreadInit'])]
(Q/'host-evidence.txt').write_text('\n'.join(proof)+'\n');names.add((Q/'host-evidence.txt').relative_to(R).as_posix())
apk=Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.122-Multiplayer-Waiting-Room-Test.apk')
out=Path('C:/timerApp/releases/Warzone-2100-Android-0.99.122-Multiplayer-Waiting-Room-Source.zip');frozen=Path('C:/timerApp/releases/0.99.122-multiplayer-waiting-room')
assert not apk.exists() and not out.exists() and not frozen.exists()
frozen.mkdir();shutil.copyfile(apk_source,apk);shutil.copyfile(apk_source,frozen/apk.name)
delivery={'version':'0.99.122','versionCode':95000222,'apk':str(apk),'apkSHA256':identity['sha256'],'source':str(out),'normalDemoAds':True,'retainedSigningIdentity':True,'exactInstalledAPK':True,'focusedChecksStoppedUTC':verification['focusedChecksStoppedUTC'],'remainingUnverified':limits,'publication':False}
manifest={n:sha(R/n) for n in sorted(names)}
print('Packaging complete121 source plus',len(names),'current overlay files',flush=True)
with zipfile.ZipFile(base) as old,base.open('rb') as raw,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as new:
 entries=sorted(old.infolist(),key=lambda e:e.header_offset)
 for i,entry in enumerate(entries):
  if entry.filename in names:continue
  end=entries[i+1].header_offset if i+1<len(entries) else old.start_dir;raw.seek(entry.header_offset);clone=copy.copy(entry);clone.header_offset=new.fp.tell();left=end-entry.header_offset
  while left:
   block=raw.read(min(4*1024*1024,left));assert block;new.fp.write(block);left-=len(block)
  new.filelist.append(clone);new.NameToInfo[clone.filename]=clone;new.start_dir=new.fp.tell();new._didModify=True
 for n in sorted(names):new.write(R/n,n)
 new.writestr('MULTIPLAYER-122-SOURCE-MANIFEST.json',json.dumps(manifest,indent=2));new.writestr('MULTIPLAYER-122-DELIVERY.json',json.dumps(delivery,indent=2))
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 for n,digest in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==digest,n
assert sha(apk)==identity['sha256']==sha(frozen/apk.name)
delivery.update(sourceSHA256=sha(out),sourceBytes=out.stat().st_size,apkBytes=apk.stat().st_size,completeSourcePreserved=True,overlayFiles=len(names))
(Q/'DELIVERY.json').write_text(json.dumps(delivery,indent=2))
for name in ['DELIVERY.json','VERIFICATION.json','checks.final.json','integrity.json']:(frozen/name).write_bytes((Q/name).read_bytes())
shutil.copyfile(Q/'final-room-core-complete.png',frozen/'Waiting-room-preview.png')
print(json.dumps(delivery,indent=2),flush=True)
