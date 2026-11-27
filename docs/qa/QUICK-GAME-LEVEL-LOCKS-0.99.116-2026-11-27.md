# Quick Game locked-level icons — 0.99.116

Documentation-only GitHub record. App implementation and APK/source artifacts remain local test deliveries; this record does not publish app code, APKs, feeds or Play builds.

## Requested behavior

The user approved the single Quick Game mockup with a closed padlock beside every locked level number, then explicitly included the other maps and all 100 levels. They clarified that locks must disappear as levels unlock on completion. Level 1 starts without a lock; completing level 1 leaves it unlocked and removes level 2's lock. Completing level 10 unlocks level 11 on map 2; completing level 99 removes level 100's lock. Completed levels never have a lock.

## Implementation and cause

The existing screen only dimmed and disabled locked choices. Native view inspection and an actual screenshot on 0.99.115 confirmed no lock images. All 10 maps reuse `QuickGameSetupView`'s ten-cell grid. `QuickTowersProgress` defines the ten map IDs, ten levels per map, and sequential progress 1–100.

Each refresh now derives both the lock label and cell enablement from the existing `progress.canPlayLevel(level)`. A locked label is one native vector padlock plus the existing number, centered together using an `ImageSpan` and nonbreaking spacing. An unlocked label is plain number text, replacing the previous spanned label and removing its lock immediately. The fixed dark-brown icon remains readable on the muted parchment plate; the orange selected tile is retained. Accessibility descriptions still identify the level and completed/next/locked state.

Files: `QuickGameSetupView.java`, `res/drawable/wt_level_lock.xml`, version metadata. No progression, rewards, level/map data, saves, native engine or gameplay rules change. The existing normal win path saves completion through `QuickTowersProgress.complete()` and returns Home; reopening Quick Game constructs the correct next map and refreshed locks.

## Focused fixture and verification

Use the owned emulator5562 temporary data only. Preserve the exact original `quick_towers_progress` preference, including whether `completed_level` existed. The external helper may seed boundary progress for UI checks and invoke the real completion method; restore the original preference afterwards. These are disclosed progress fixtures, **not playthroughs of 100 levels or waves**. The helper is excluded from the delivery APK.

Required checks: exact installed APK hash; all 100 level buttons across all ten maps at fresh progress and at full completion; disabled locked tapping; compact level-100 icon/number layout; completion boundaries 1→2, 10→11, 90→91 and 99→100; completed level 100 without a lock; return/reopen persistence; actual wide/compact screenshots; and restored original progression. Use physical map arrows and native bounds rather than assuming stale accessibility coordinates.

Original fallback APK/source 0.99.115 and all saved/prepared data are retained. Keep a normal demo-ad test APK and full matching source archive. This task starts 19:19:07 UTC on 27 November 2026; the one-hour ceiling is 20:19:07 UTC, including setup/recovery. Finish as soon as relevant checks pass. No full wave runs or unrelated renderer/native regression suite are necessary for this icon-only change.

## Completed verification

The exact installed APK passed its hash check. Runtime checks and actual screenshot inspection stopped at **19:25:08 UTC**, then the app/observer was stopped. The original stored/absent preference and completed value were restored and the screen was reopened to verify its matching lock state.

- Physically browsed all ten maps with fresh progress and verified every level 1–100: level 1 had no lock; all remaining locked choices had exactly one lock and were disabled. A physical tap on locked level 100 did not enable Play.
- Physically browsed all ten maps again with the temporary all-completed fixture and verified no padlocks on all 100 completed choices.
- The real completion method accepted the seeded boundaries 1, 10, 90, 99 and 100. Checks confirmed level 2, next-map level 11, final-map level 91 and level 100 lost their locks appropriately. Completed level 100 retained no lock. The next-map state persisted after closing/reopening Quick Game.
- Actual 2400 × 1080 and 1280 × 720 screenshots were inspected: centered icons match the approved mock, the locked three-digit level 100 fits, and unlocked levels have clean plain numbers. Accessibility descriptions and enablement agree with the icons.

These were seeded progression/UI checks using the exact APK, not full 100-level gameplay. No engine or wave runs were needed. Curated evidence, the approved mock, individual checks and exact artifact hashes are retained with the complete source and frozen delivery.


## Frozen delivery hashes

- APK: `Warzone-2100-Android-0.99.116-QuickGame-Level-Locks-Test.apk`; SHA-256 `c99811de2a9520259054f260a2c7c1d872a01b5845f380bd3167f3883238fea8`.
- Complete matching source: `Warzone-2100-Android-0.99.116-QuickGame-Level-Locks-Source.zip`; SHA-256 `2aa472e08ff129cccec0ff3b9b399f80100ac8755b418a66de7d63bfcfe3935e`; 3,429,103,099 bytes.
- Normal demo-ad build and retained signing identity passed. Exact APK installed/verified, full-source overlay hashes checked. Product asset sizes and CRCs match 0.99.115; Android's generated DEX profile changes with Java compilation.
- Only this documentation is uploaded to GitHub. These APK/source names identify preserved local test deliveries.
