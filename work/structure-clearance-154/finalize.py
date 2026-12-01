from pathlib import Path
import json,hashlib,shutil,datetime
Q=Path(__file__).resolve().parent;R=Q.parents[1]
O=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs')
b=json.loads((Q/'BUILD-r3.json').read_text());sha=b['sha256'];m=json.loads((Q/'FINAL-MODES.json').read_text());lineage=json.loads((Q/'FINAL-LINEAGE.json').read_text())
assert all(m[k]['passed']for k in ['towers','quick','maze','mp'])
assert all(m[k]['apkSha256']==sha for k in ['maze','mp'])
assert lineage['finalCandidate']==sha and lineage['allNonMPAssetsUnchanged']
assert all(m[k]['apkSha256']==lineage['previousCandidate']for k in ['towers','quick'])
assert json.loads((Q/'INSTALLED.json').read_text())['sha256']==sha
cache=json.loads((Q/'FINAL-CACHE.json').read_text());assert cache['ready'] and len(cache['files'])==9 and all(f['bytes']==f['expected']and not f['partial']for f in cache['files'])
assert json.loads((Q/'CLEANUP.json').read_text())['externalObserverStopped']
history=json.loads((Q/'checks.json').read_text());eligible={sha,lineage['previousCandidate']}
checks=list({v['name']:v for v in history if v['candidate']in eligible}.values())
assert all(v['passed']for v in checks),[v for v in checks if not v['passed']]
match=json.loads((Q/'APK-SOURCE-MATCH.json').read_text());assert match['apkSha256']==sha and all(v['matches']for v in match['assets'])
verification={'dateUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'apkSha256':sha,'versionCode':95000263,'device':'owned emulator-5562','modes':m,'assetLineage':lineage,'passedAssertions':len(checks),'checks':checks,'fixture':{'seededUnits':False,'mp':'Unlisted local desktop4.7 host, Firefight, T1 advanced bases and one AI. No public room.','maze':'Normal retained campaign mission, existing Free camera mode used to stabilize position checks.'},'iterations':{'fixed':'MP uses a separate private UI runtime: its queued-site branch and restricted native geometry mailbox reader were added in r3.','selection':'Initial native truck-selection acknowledgements timed out during startup. Existing selected units were retained; public retry and the established MP phase/cover/physical-presentation readiness barrier were used. No input timing fix is claimed.','camera':'The initial Maze test spent stock correctly but its following camera changed projected coordinates; superseded by Free camera plus exact actual-command tile checks.','presentation':'Immediate MP post-close black capture rejected. Focused final same-APK Back/wheel/Build/close journey required an actually visible settled battlefield.'},'limits':['New-placement and queued-site clearance only: existing buildings in saves/authored layouts are not moved.','Occupied/collision tiles, units and movement rules remain unchanged.','Focused placement checks across engine paths, not every map/mission or complete games. No physical-phone, public-internet or mixed-build MP certification. MP participants should use matching builds.','Towers and Quick observations are r2; every non-MP asset/native binary is byte-identical in final r3. Maze position checks and MP queue/construction/returns ran on installed final r3.','The prior large-viewport Quick emulator rendering limitation was not addressed or recertified by this placement fix.'],'published':False}
(Q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))
verification['iterations']['presentation']='Immediate MP post-close black capture rejected. A focused return attempt then stalled during native startup before obtaining a world snapshot; no further setup loop was repeated. Settled MP post-close visibility remains unverified.'
verification['limits'].append('MP construction/placement was visibly captured and native completion passed, but the immediate post-close image was black. A separate settled return check was blocked by emulator startup. Do not treat it as a passing visual return or a renderer repair.')
(Q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))
b['verification']='Native model-derived clearance: focused Towers/Quick evidence with exact unchanged-asset lineage and final r3 Maze/MP runtime checks. Settled MP post-close visibility remains unverified; see VERIFICATION.json.'
(Q/'BUILD-r3.json').write_text(json.dumps(b,indent=2))
O.mkdir(parents=True,exist_ok=True);target=O/'Warzone-2100-Android-0.99.154-Structure-Clearance-Test.apk';assert not target.exists()
shutil.copy2(b['candidate'],target);assert hashlib.file_digest(target.open('rb'),'sha256').hexdigest()==sha
shutil.copy2(Q/'VERIFICATION.json',O/'Structure-Clearance-0.99.154-Verification.json')
for src,dst in [('maze-spaced-defences.png','Structure-Clearance-Maze-0.99.154.png'),('delivery-towers-final-built-battlefield.png','Structure-Clearance-Towers-0.99.154.png'),('delivery-mp-final-construction.png','Structure-Clearance-MP-0.99.154.png')]:shutil.copy2(Q/src,O/dst)
notes='''# Structure clearance 0.99.154 test update

Enlarged defences now reserve room using Warzone's loaded original PIE model bounds and the exact scale constant used by the world renderer. Native fixed-point rotations and footprint margins are retained. There is no guessed building-size table or manual per-building padding. Completed structures, foundations, native planned blueprints and the app FIFO use corresponding model clearance. Quick/Maze validate before consuming stock. Walls, gates and modules retain their connection/upgrade behavior.

Applies to the shared FFA/Challenge/Maps, Towers/Survival/Quick, Maze and multiplayer engine paths that carry the retained 2x defence rendering. The separate stock Campaign engine has no such enlargement and is unchanged. Existing buildings in saves/authored layouts stay in place. This does not resize occupied/collision tiles or change units, weapons, prices or movement.

Focused checks: two normal enlarged bunkers completed in Towers; immediate neighbour sites rejected for queued and completed buildings, separated sites accepted. Quick and Maze physical rejected placements retained stock, while separated placements consumed stock. Final Maze used Free camera and checked actual native command coordinates. Private MP passed native queue/finished-building spacing and normal construction, with the battlefield visible during placement/construction.

Final installed APK is r3 / 95000263. Its final MP runtime/mailbox repair changed exactly three MP entries versus r2; every non-MP asset and native binary is identical. Towers/Quick evidence is r2 with that verified lineage; Maze position checks and MP construction checks ran on final r3. Earlier failed checks and fixture records are retained rather than discarded. Initial selection-acknowledgement timeouts and the moving Maze camera were handled separately; no selection-timing fix is claimed.

Unverified: the immediate MP post-close screenshot was black and was rejected as visual-return evidence. A focused return-only attempt then stalled during native startup before a world snapshot. Setup was not repeated again. Settled MP return visibility remains unverified; no renderer repair is claimed. This limitation does not replace the observed successful native spacing/queue/construction results.

Owned emulator-5562 only; viewports 2400x1080 and 1280x720. Normal starting units were reused, with no seeded units or defences. MP used an unlisted local desktop4.7 host and AI. Matching MP builds are required for testing; public-internet/mixed-build compatibility and physical phones were not certified. This is focused placement verification, not every map/mission or full games. The prior large-viewport Quick emulator rendering issue was not addressed by this change.

Install as an update over the retained signed test app. The same nine cached data payloads are reused; no uninstall or data clear. Previous APKs, source archives, saves and other emulator sessions remain preserved. No GitHub, VPS/feed, SourceForge or Google Play publication.
'''
(O/'Structure-Clearance-0.99.154-Notes.md').write_text(notes)
print('Prepared local delivery:',target,sha)
