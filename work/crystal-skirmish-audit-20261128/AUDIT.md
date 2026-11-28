# Crystal Skirmish error — audit only, 2026-11-28

User requested investigation while they collect more issues. No app, engine, map, preference, APK, GitHub, VPS or SourceForge changes are authorized by this audit request. No emulator launch, build or new gameplay test was performed.

## Observed screen / step 1: Crystal Skirmish battlefield — error present

Evidence: the exact user-supplied `Krystal error.png`, copied unchanged as `01-crystal-skirmish-error.png`. Header identifies Centerpede / T4 / three Cobra bots / VTOL off. A large native console box displays the clipped diagnostic `loadJsonStructureInit:907` for `multiplay/maps/ffa-crystal-skirmish/struct.json`. The message is not readable in full on this screen and obstructs the battlefield. Screenshot alone does not establish whether gameplay, rewards, input or accessibility are otherwise working.

The screen also shows the older-style Base/Stop/All Combat/Repair controls. Whether this reflects an explicit Original UI preference, an older installed build or a wheel activation failure is unverified; do not conflate it with the confirmed map-data error. No Save/Menu buttons are visible in the screenshot. Retain Crystal Skirmish's no-Save rule.

## Confirmed source / packaged-data cause

The matching native source `/home/punkech/wz-blueprint-20261107/source/lib/wzmaplib/src/map.cpp:907` reports `%s: Missing required player/startpos key for structure: %s`, then continues without loading the invalid structure. Its `jsonGetPlayerFromObj` helper accepts `player: "scavenger"`, accepts numeric startpos, and rejects null startpos. The error string is also present in the bundled native WASM.

The original retained Centerpede archive has 24 A0HardcreteMk1Gate structures (IDs 309–332), each owned by `player=scavenger`, without a startpos. `tools/build-crystal-skirmish.py` object_rows copies only startpos for structures/droids and discards player. ConfigParser.getint on the missing startpos returns None, emitted as JSON null. Consequently all 24 gates in map/ffa-crystal-skirmish/struct.json have startpos:null and no player field. The 60 player-owned structures have valid startpos values 0–3. All 32 starting droids have numeric startpos values.

The base64 structure JSON in crystal-skirmish-map.js matches that authored JSON. The exact delivered/published 0.99.119 APK contains identical crystal-skirmish-map.js bytes. Thus the malformed gate ownership is established in the released artifact, rather than inferred from an unbuilt local change. Loader behavior skips invalid gate rows; the exact in-game consequences still need a focused native check once fixes are authorized.

## Proposed repair scope, pending the user's full issue list

Preserve authored player/scavenger ownership in the converter rather than assigning these gates to a playable side. Validate every converted structure/droid has an accepted ownership representation. Regenerate only the affected map payload after confirming the intended static-neutral structures versus No Scavengers rules. Then verify the absence of this exact native diagnostic and the intended gate/starting-force state in the exact new APK, without extending into a long general gameplay suite. Audit other converter consumers before changing a shared helper.

The console's clipped raw error is a separate presentation finding; hiding the error alone would leave the malformed map data. No fix has been applied. This is a screenshot-and-source audit, not a full captured Rewards-to-battlefield journey or accessibility certification.
