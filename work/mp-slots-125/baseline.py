from pathlib import Path
import zipfile,json,datetime,hashlib
R=Path.cwd();Q=R/'work/mp-slots-125';files=['app/build.gradle.kts','app/src/main/assets/multiplayer/index.html','app/src/main/assets/multiplayer/room-ui.js','app/src/main/assets/multiplayer/room-ui.css','AGENTS.md']
with zipfile.ZipFile(Q/'before-edit.zip','x',zipfile.ZIP_DEFLATED) as z:
 for f in files:z.write(R/f,f)
(Q/'AUDIT.md').write_text('''# Slots UI125 scope
Evidence: user phone Screenshot_20261128-175400.png shows full-screen Android native select listing TA/TB/etc. Actual HTML uses native team and position selects, option captions are prefixed T/S. The room plate asset itself has a decorative orange stripe under the text.

Checks: replace both selects with one section titled Slots and a custom in-room slot list; Slot1 etc as current/option captions; only native allowedPositions may move; native host confirmation/locks retained; current slot is not a new request; selection, direct touch scroll, Back/outside close, permission changes, room re-entry and compact layout; remove accent stripes/underlines only in MP waiting-room controls, retaining paper/olive theme; browser, home and gameplay untouched. Preserve124 APK/source. Local125 test APK/source, no publication.
''')
(Q/'baseline.json').write_text(json.dumps({'startUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'homeSHA':hashlib.sha256((R/'app/src/main/java/com/rbabbit/blocknight/warzone/HomeLayout087.java').read_bytes()).hexdigest()},indent=2))
