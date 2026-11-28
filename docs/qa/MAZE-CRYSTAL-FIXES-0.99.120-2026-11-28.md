# Maze Escort and Crystal Skirmish — focused delivery record

2026-11-28. Version0.99.120 / 95000220. Local user-test APK only; approval of published0.99.119 does not approve publication of this new build.

## Reproduction and changes

The published0.99.119 map payload and original Centerpede archive confirmed that 24 neutral gates lost `player=scavenger` during conversion and instead received `startpos:null`. Native `lib/wzmaplib/src/map.cpp:907` rejects missing ownership. Restoring ownership exposed a separate legacy-map warning from `src/game.cpp:6345`: ID314 at native tile2,12 lies inside the current engine's three-tile exclusion margin. The exact test is `<3` or `>dimension-3`; tile27 on this30-tile map remains valid. The converter now omits only that previously rejected neutral gate, retaining 23 valid gates and all60 playable-owned structures. It raises for unsupported ownership or other invalid border structures. The original WZ archive is unchanged.

Maze's old two-row header and upper-right menu were reproduced on native mission1 before edits. The approved refined option2 is retained as `work/maze-crystal-fixes-120/approved-mobile-rail-reference.png`. Maze-only changes consolidate the real mission status into the logo header, remove duplicate upper controls and three redundant picker headings, and create a compact vertical tier rail beside a touch-scroll list. Taps use the native available tier catalogue; locks and stock continue to follow native snapshots. The wheel retains Build, camera/follow, convoy speed, Intelligence, Start Escort and Menu. Return stays at the wheel position; no Save or other modes' unsupported services were added.

## Exact APK checks

Installed APK SHA256: `26b90cfb5846e1d3fa3709df14a5d76e3ff789b5dbc4a973cdad30a009d1ac91`. Host APK and installed package bytes matched. Retained signing identity verified by apksigner. Release compilation and affected JavaScript syntax checks passed.

The final build passed23 focused checks, recorded in `work/maze-crystal-fixes-120/checks.jsonl` and `VERIFICATION.json`. Real physical taps/swipe exercised the header, six Maze actions, same-position menu, direct list scrolling without native build/camera leakage, direct Build close/reopen, Intelligence close, native camera/speed acknowledgements, Start Escort and return through Maze to Home. The actual first ambush unlocked T2; T1/T2 switching selected the corresponding lists while T3/T4 remained locked.

A temporary view-only wrapper of the exported UI snapshot presented T3/T4 unlocked and an exhausted item. Each tier became enabled, removed its lock and selected the corresponding catalogue; the exhausted item remained disabled with 0 left. This did not seed native units, positions, research, currency or progression. The wrapper and real stock/tier were restored before normal return, and the app was subsequently force-stopped.

Crystal's actual engine filesystem contained83 structures, 23 neutral gates and no invalid ownership. The final native console was checked for both ownership and border-placement diagnostics, with none present. The final screenshot was also inspected: the reported error overlay is absent. Crystal's menu still omits Save; normal return restores Towers controls.

## Screen review

Inspected final wide and phone screenshots against the approved rail reference. The logo/status remain in one row; the rail and item list fit inside the phone viewport, rows retain readable names/stock/info, and redundant headings are absent. `FINAL-maze-picker-phone.png` intentionally records an already-swiped list, so the partially clipped first row demonstrates normal scroll position. There is no down-arrow step required. The native game art and icons are retained; no new full-screen illustration is bundled. The small lock SVG uses the existing Phosphor icon family and its retained MIT licence.

Wide physical viewport2400×1080 / WebView1284×578. Phone physical1280×720 / WebView1063×598. Recorded dimensions came from the actual host WebView, not the game iframe. The wide viewport was restored at completion.

## Fixture recovery and limits

Owned emulator-5562 only. Sessions5558/5560 and the physical phone were untouched. Large-APK installation exhausted Android's normal reservation. Recovery retained app data with `uninstall -k`, temporarily lowered the owned emulator's storage reservation for installation, then restored both global settings to their original null values. No app data clear or prepared-save reset was performed. Earlier fixture timeouts/coordinate errors and superseded candidate diagnostics are retained and clearly separated from final checks. A candidate's ownership-only log check missed the border warning; screenshot review caught it, and final diagnostics reject both error classes.

No complete Maze mission, later-wave native T3/T4 progression, broad other-mode regression, physical-phone verification, production, purchases, ad-network or new persistence suite was run. Testing stopped after the scoped checks. Native engines, media and all APK assets other than the four changed presentation/map JavaScript/CSS assets and added lock SVG match the retained0.99.119 asset inventory. Existing APKs/source archives and game data are preserved. Publication remains gated on user testing and explicit approval of this exact APK.
