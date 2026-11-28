# Maze Escort and Crystal Skirmish — 0.99.120

Local test delivery, version code 95000220, normal demo ads and retained signing identity. No GitHub/VPS/SourceForge/update-feed publication of this build.

Crystal Skirmish now retains the authored neutral gate ownership. The converter previously emitted `startpos:null`, which the native map loader rejected. One original border gate (ID314, tile2,12) also violates the current engine's placement margin; the generated map omits that already-rejected entry and retains the other 23 neutral gates. The original map archive is preserved.

Maze Escort uses the approved compact vertical T1–T4 rail, with direct touch scrolling through defence items. Redundant Build Defences, T1 Defences and design-count headings are removed. Selected, newly available and locked tiers remain distinct; unlocked tiers select their own catalogue. Exhausted items stay disabled and show 0 left. The single header retains the logo and mission/convoy/wave/route/health. Maze keeps its own six actions and Return menu at the wheel, without a duplicate top menu or unsupported Save.

The exact APK passed 23 focused checks in owned emulator-5562. Native mission1 Start Escort, convoy speed/camera acknowledgement, actual T2 unlock, swipe scrolling, close/reopen, Intelligence and return navigation were checked. T3/T4 selection and zero-stock rendering were checked with a temporary UI-snapshot fixture; later native waves were not played. That fixture was removed, the viewport/storage settings restored, and the app stopped.

See `docs/qa/MAZE-CRYSTAL-FIXES-0.99.120-2026-11-28.md` and `work/maze-crystal-fixes-120/VERIFICATION.json` for evidence and limits. Previous APKs, complete source archives and retained game data are preserved.
