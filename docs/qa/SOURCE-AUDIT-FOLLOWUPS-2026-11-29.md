# Retained source audit findings

**Coverage correction:** The user rejected the earlier audit workflow for excessive overlap around existing findings. Do not present the eight-pass count below as eight independent whole-app audits. Read [the fresh coverage review](SOURCE-AUDIT-FRESH-COVERAGE-2026-11-29.md) for additional areas, newly established Quick Game/save-screen/Hub issues, rejected suspicions and remaining coverage limits.

User requested that these findings be remembered, then requested source-only passes 2 through a final pass 8. These are pending fixes, not implemented changes. No new build, tests, emulator work or publication is authorized by these audit requests.

First pass, against published 0.99.143 source:

1. Cloud backup omits Quick Game saved matches (`quick-saved-games`) and Maze Escort's `maze_escort_campaign` mission progress. Quick Game cleared-level progress is already included. Extend collection, validation, restoration and backward compatibility together; preserve existing saves and progress.
2. The HTML language scanner can translate player-entered blueprint names in the compact library and designer name button. Protect all user-name display nodes; preserve stored names and normal UI translation.
3. Manufacturing's VTOL factory selector references `/warzone/build-icons/A0VTolFactory1.png`, which is absent from app and data source assets. Use a valid identity-based icon.
4. Command Wheel's Machinegunner/Flamer cyborg artwork workaround matches English visible names. Replace name matching with stable component/template identity so translated names keep their artwork.

References: `PlayGamesBackupStore.java:43,147,154,368`, `MazeEscortCampaign.java:19`, `MainActivity.java:198`; `warzone/ui/language.js:6`, `warzone-command-pages.js:825,828,880`; `warzone/ui/command-wheel.js:223`.

Scope reviewed in first pass: startup launchers, save/cloud paths, shared localization/UI, updater/data downloading, and multiplayer lifecycle. This was not an exhaustive native-engine audit or runtime verification. Campaign launch and Towers' visible loading-screen clearance remain unverified from the 0.99.143 repair; do not claim either passed.

## Second pass

Reviewed additional paths: saved-game archive validation and restore, reward wallet transactions and receipts, map catalogue/download installation, campaign video installation/cancellation, music playback/disposal, Hub/replay request lifetime, and ad/purchase completion handling. Source review only; no builds, tests, emulator activity or publication. Only this record and AGENTS.md pointers were changed.

5. The cloud backup also omits permanent local map records from `warzone_map_records`: wins, best waves, best times and counted-run identities. `MapRecords.java:15,26,36,49,67` owns these records, but `PlayGamesBackupStore` collects only its explicit wallet/blueprints/Quick-progress preferences and allowed files. On a new device, a cloud restore therefore does not restore those local records. This can also remove the won-map access exemption for non-first FFA/Challenge/downloaded maps: `MainActivity.java:709-717` calls `MapRecords.canStart`, whose win test uses this omitted store. Towers completed-map access has a separate wallet-backed path and should not be described as universally lost. Expand the pending cloud-backup fix to cover these durable records, with validation, restore and backward compatibility.

No additional definite high-impact defect was established in the other second-pass paths. This is not a claim that those paths are fully tested or bug-free. Dormant/legacy code concerns and speculative failure cases were not promoted to pending fixes.

## Passes 3–8

These passes reviewed maintained Android/HTML/JavaScript integration paths, not every line of upstream Warzone or generated/minified engine loaders. No runtime tests, builds, emulator work, uploads or product source edits were performed. Documentation is the only authorized mutation.

| Pass | Reviewed paths | Result |
| --- | --- | --- |
| 3 | MainActivity and MultiplayerActivity navigation/lifetime; battle-session guards on delayed startup; Back/IME handling; BattleControls generation/reset; ArmySteeringPad release on focus loss/detach/resize | No new definite defect established in the traced paths. Session guards exist on paced startup callbacks. |
| 4 | Shared command mailbox/acknowledgements, manufacturing request epochs and factory checks, Build reopen lifecycle, research open/close/queue state, touch cancellation/modifier release, Patrol and VTOL command routing, construction display | Found custom canvas construction-status labels bypassing localization (item 6). No new definite native command/production defect established. |
| 5 | Raw TCP connect/write/read/close lifetime and queue bounds; HTTP request identities/cancellation/family fallback; room controls/host permissions; spectator ownership gates | No new definite transport defect established. Previously requested spectator-control cleanup remains incomplete (item 8); this is not a new ownership-bypass finding. |
| 6 | Save archive identity/CRC/hash/path bounds; cloud collection/staging/journal/rollback; blueprint persistence and legacy/native recovery; Play Games preparation gate | Found native-template recovery's ignored failure result (item 7). Retained the previously found cloud omissions. |
| 7 | Native/HTML language selection and protected content; canvas-vs-DOM text; Guide/Hub language bridge; artwork identity; direct/Play source-set updater separation, manifest permissions and install-time asset-pack configuration | Existing name/art gaps confirmed. Guide has language.js and the language bridge; do not incorrectly report it as unconnected. No new build-channel defect established by source inspection. |
| 8 | Cross-flow failure recovery; callback repair at both Campaign/Towers launch sites; loading overlay/status ownership and timeout return-Home listeners; final review of trigger/consequence for every retained issue | Found hidden launch-failure recovery control (item 9). Prioritized backlog below. No claim of gameplay readiness or perfection. |

6. Custom construction status labels in `warzone/ui/build-display.js:93-100,120` return literal English (`UPGRADE`, `UPGRADING`, `QUEUED`, `FULL`, `BUILD FIRST`, `UNAVAILABLE`) and draw with `ctx.fillText`. The file does not call the shared translation service. `language.js` excludes canvas content, so the DOM observer cannot translate these labels. Translate UI status keys before measurement/drawing, retaining numeric counts and language fallback. Audit other custom-painted text under this same fix; do not translate native names or player content indiscriminately.

7. `warzone/blueprint-recovery.js:41` discards the boolean returned by `AndroidBlueprintRecovery.importNativeTemplates`; `bridge.complete(ok)` only reflects the legacy-library path and outer exceptions. `BlueprintStore.java:90-93` can return false when recovery/persistence fails, and `PlayGamesController.java:380-384` relies on the preparation result. Native recovery failure can therefore be reported as successful preparation. Propagate a genuine persistence/recovery failure while keeping unreadable originals intact. Do not claim designs were deleted, that a missing cloud design was reproduced, or that every commit(false) necessarily produces an incomplete backup: Android may have updated in-memory preferences even when durable persistence fails.

8. Retained, previously requested MP spectator cleanup: Command Wheel still renders its All Combat/Repair flags and derives its power bar without an ownership/spectator hide condition (`warzone/ui/command-wheel.js:295-303`). The shared wheel can retain Base/Stop menu controls as unavailable entries. `multiplayer/session.js` hides original owner-only controls and raw MP power through `ownerAllowed`, and native command routing rejects spectator orders; those protections must be preserved. The pending work is hiding the requested spectator-only clutter (including the previously circled native icon where applicable), not changing spectator authority. Exact current screens have not been retested.

9. Launch-failure recovery is hidden. `MainActivity.java:1641-1648` (`showEngineFailure`) hides the spinner and sets the loading status TextView to GONE, while leaving `loadingOverlay` attached. Timeout paths at `2735-2736`, `2792-2795`, and `2823-2824` attach return-Home clicks to that same hidden TextView. `WarTableLoadingView` intercepts touches but has no alternate recovery action. Consequently a failed/timed-out launch can remain behind loading artwork without a visible working Home/Retry action; Back during loading falls through toward Activity exit rather than the normal game/Home route. Keep technical details log-only as requested, but expose a plain failure state with a reachable Home/retry control. This is separate from the callback receiver fault fixed in143 and is not proof of a new Campaign/Towers runtime failure.

## Pending work order

1. Restore a visible, nontechnical launch-failure recovery action (item 9).
2. Repair cloud coverage as one compatibility-aware change (items 1 and 5), and propagate blueprint recovery failures (item 7).
3. Repair user-content protection and custom-painted localization (items 2 and 6).
4. Replace missing/name-dependent artwork by identity (items 3 and 4), and finish the retained spectator presentation request (item 8).

All remain pending. No app fix was implemented during any audit pass. Campaign launch and Towers' visible loading-screen clearance still require real verification after implementation is authorized. Further source passes alone cannot establish that the app works perfectly.
