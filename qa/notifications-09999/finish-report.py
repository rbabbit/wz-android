from pathlib import Path
import json,datetime
q=Path(__file__).resolve().parent
info=json.loads((q/'installed-5.json').read_text());payload=json.loads((q/'apk-payload.json').read_text());assert info['sha256']==payload['sha256']
assert 'Maze native launch, marker, layouts and cancel return passed' in (q/'final5.log').read_text()
assert (q/'final-native-research.png').stat().st_mtime>(q/'installed-5.json').stat().st_mtime
m=json.loads((q/'maze-layouts.json').read_text());assert len(m)==2 and all(x['layer']>x['pickerLayer'] and x['radio']['top']>=x['header']['bottom'] for x in m)
assert len(json.loads((q/'notice-presentation.json').read_text()))==3 and len(json.loads((q/'queue-fixtures.json').read_text()))==3
restored=json.loads((q/'restored.json').read_text());assert restored['appStopped'] and restored['helperRemoved'] and restored['restoredAtUtc']>'2026-11-26T19:06:34'
text=f"""# Notification verification — 0.99.99

Delivery APK: {info['apk']}
SHA-256: {info['sha256']}
Installed APK matched this hash. APK signature verified; installed runtime JS/WASM/CSS compared with source, frozen asset-pack data verified unchanged. No publication.

## Audit and changes

Audit preceded edits: real blue native startup/settings and Mortar Pit completion banners reproduced on0.99.98. AUDIT.md inventories console active/info/history, native notification cards, generic HTML notices, research queue working/success/error, command/build/sidebar messages, Quick/World hints, wave-incoming feedback, Maze radio/ambush/briefing/results, multiplayer toast/lobby feedback and Android app feedback. The notification palette is black, white and neutral outlines. The amber gameplay HUD and team/game artwork retain their approved colours.

console.cpp and notifications.cpp are source-compiled for offline/MP. Three native093 link lineages retain all other existing objects. Isolated warm caches unchanged, no WASM binary patching; loader ASM_CONSTS/VFS/package protocols checked. Survival remains paired with Towers. Native notification cards' separate blue palette97 is overridden only under the app's transient marker.

## Observed checks

* Exact candidate5/delivery APK: cached a_maze native FFA launch; real Mortar Pit selection/assignment through the existing research UI and actual completion. Screenshot final-native-research shows the fitted black/white native banner. No completion seeded.
* Exact delivery APK: Maze mission1 briefing, Begin Escort, native ready phase, live ambush marker; compact1280x720/density320 and tablet2048x1536/density240 notification geometry. Mounted radio panel displayed explicitly labelled diagnostic text. Final screenshots reviewed for clipping and layering above the open defence picker. Radio y102 clears live header; its layer exceeds picker. Return confirmation and Cancel return checked.
* Candidate4: real timed generic notification on2400x1080/320,1280x720/320 and2048x1536/240; long text wrapped, black/white border/text, automatic dismissal. Research queue working/done/error presentation fixtures using the existing production status functions, and real Android app-feedback bridge. These fixtures affect presentation only; no unit destruction, failure, reward, outcome or radio game event was seeded.
* Candidate4-to5 byte comparison proves identical native payloads, notice JavaScript and Android classes. Sole CSS addition is the scoped Maze radio z-index. Native research and affected Maze journey were repeated on candidate5. Changed paths, not unrelated long gameplay suites, were repeated.
* Existing return dialogs, wave-incoming feedback and multiplayer toast/lobby messages were already black/white; the wave expanded state is explicitly neutral even with amber gameplay selection. Original UI remains selectable/default; its global notification hook is source-verified.
* JavaScript syntax, CRLF-aware whitespace check, release compilation, installed/signature/payload hashes passed. Local demo-ad build flags retained.

## Limits and fixture notes

Every rare gameplay event was not individually triggered. Unit/truck loss, queue failures and radio layout were presentation fixtures; no claim of winning/losing a full campaign. Native notification cards, console history/info variants and live multiplayer notifications are source/integration-verified, not all individually exercised in a live session. No live multiplayer match/ad serving/Play purchase test was run for this notification-only task. Android OS-owned toast/permission UI retains its system presentation.

The owned headless renderer already showed black terrain in the before baseline; terrain code/data were not changed here. This is not claimed as graphics verification. One observer restart invalidated an early Maze fixture; diagnosed separately and replaced with normal existing menu navigation. Candidate4 screenshot review caught a real compact radio/picker occlusion despite rectangle checks; fixed the layer, strengthened the assertion and visually reviewed the retry.

Testing used owned5562 only. Initial30-minute cap, approved15-minute extension, then explicitly approved5 extra testing minutes for the discovered layering fix. Waiting for the second approval was excluded; budget.json retains actual timestamps. Test environment restored: {restored['restoredAtUtc']}. Helper removed, app stopped,1080x2400/density320/free0 restored. Prior APKs/source archives/saves/prepared states preserved. Source packaging/integrity checks occur after runtime testing stops.
"""
(q/'VERIFICATION.md').write_text(text)
(q/'DELIVERY.json').write_text(json.dumps({'version':'0.99.99','apk':info,'verification':'VERIFICATION.md','restored':restored,'notificationFixturesDisclosed':True},indent=2));print('Verification report bound to delivery hash')
