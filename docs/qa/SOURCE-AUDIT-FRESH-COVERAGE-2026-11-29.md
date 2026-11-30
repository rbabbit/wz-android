# Fresh coverage audit after workflow correction

The user correctly challenged the earlier passes for repeatedly concentrating on previously identified fixes. The earlier eight-pass count must not be presented as eight independent whole-app audits. This review deliberately followed additional mode rules, screen state and Hub data calculations rather than recycling the old backlog.

Source baseline: published 0.99.143 app source, with documentation-only local changes. No product edits, builds, tests, emulator activity, external-service queries, commits or publication were performed for this review. Findings below are source-level conclusions, not runtime reproductions.

## New findings

### N1 — Quick Game's first action after loading can be discarded as a duplicate

Priority: gameplay correctness.

- `app/src/main/assets/warzone/quick-towers.js:97,449` initializes the interface's command serial to zero and uses `String(++serial)` as the request nonce.
- `quick-towers-rules.js:87,196-197` stores the last processed nonce in `quickTowerState` and rejects an equal nonce.
- `quick-towers.js:481-500` restores the original native scriptstate without changing that saved nonce. `quick-towers-rules.js:339-344` updates the session on game load but leaves `quickTowerState.lastNonce` intact.
- Trigger: save after processing exactly one Quick command (saved nonce `1`), load that save in a new interface instance, then issue the first command. The interface sends nonce `1`; the rules reject it as an already processed command. A later snapshot still containing nonce `1` can satisfy the interface's acknowledgement check at `quick-towers.js:605-608`, even though the requested new action was not performed.
- Pending fix: use command identities unique across interface instances/loads, or explicitly reconcile/reset the restored command identity safely. Preserve native world, timers and quotas.
- Future focused verification, only when authorized: save after one placement/map action, load in a new session, issue a different first action and inspect its actual native effect rather than just the acknowledgement.

### N2 — Deleting the selected save leaves stale details when other saves remain

Priority: ordinary saved-game UI correctness.

- `SavedGamesView.java:113-122` refreshes the save list without clearing or validating `selectedId`.
- The detail/preview setter runs only when selection is empty or the row ID matches (`187-188`). Selection is cleared only when there are no remaining valid saves (`234-235`).
- Trigger: select a save, delete it while another save remains. MainActivity's delete callbacks refresh this same view (`387`, `824-825`, `939-940`, and the other mode delete handlers). No remaining row matches the deleted `selectedId`, so the details panel keeps the deleted save's information and no replacement row is selected.
- Pending fix: reconcile selection against the refreshed list and select an existing remaining row, or explicitly clear/hide its details. The row LOAD actions still capture their own correct IDs; do not describe this as proven wrong-save loading.

### N3 — Hub leaderboard membership conflates separate matches sharing a start timestamp

Priority: conditional statistics correctness; not a game simulation defect.

- `hub/hub-data.js:51` filters matches by the selected leaderboard.
- At `71` it records accepted start timestamps, and at `75` it retains each account's games using only those timestamps rather than the already available unique match IDs.
- Trigger: two distinct valid records have the same `startDate`, with one accepted by a board and the other excluded (for example a 1v1 and an FFA). Players appearing only in the excluded game can retain that game in the account list and appear in the wrong board, with incorrect game counts/eligibility. `normalize` permits distinct record IDs for such records and does not require unique start dates.
- Pending fix: use match IDs or the actual accepted game objects for membership. Do not change the Elo numerical method under this fix.
- Current public data was not fetched; occurrence in the live dataset is unverified. This is a concrete conditional code defect, not a claim that current published rankings were observed to be wrong.

## Coverage followed in this review

| Area | Additional code paths followed | Outcome |
| --- | --- | --- |
| Quick Game simulation and save/load | `quick-towers-rules.js` wave planning/spawn/tick/result/load handling; `quick-towers.js` command sending, checkpoint write/load, restored state; shared native-output session gate | N1. Old-log cross-session acceptance was investigated and rejected: `warzone-html-session.js:128` already checks the session. No other definite simulation defect established in these paths. |
| Saved-game screen interactions | `SavedGamesView` render/selection/confirmation/loading/refresh; per-mode MainActivity delete callbacks | N2. No claim that row LOAD uses the deleted ID. |
| Downloaded-map setup | `MapsSetupView` filtering, async catalogue/preview delivery, captured launch choices, team editor, busy/close handling; `MapsTeamSetup`; `MapsBotCatalog` | No new definite defect established. Display translation in the Spinner adapter does not replace its canonical underlying difficulty values; a suspected locale/difficulty issue was rejected. |
| Other mode setup/navigation | `MapPreviewPager` settle/group/resize/input state; `FfaSetupView`, `ChallengeSetupView`, `SurvivalSetupView`, `QuickGameSetupView`, `MazeEscortMenu`; Campaign dossier intro audio | No new definite defect established by source review of the selection and launch paths followed. Pixel layout, audio and actual taps were not tested. |
| Hub model and worker | `hub-data.js` normalization, identity, board filtering, ranking/query; `hub-worker.js` stream/checkpoint/generation/query paths and retained method documentation | N3. Did not change or certify parity of numerical rating rules. |
| Profile/results and secondary screens | `PlayGamesView` async tab/request invalidation; `RewardReceiptView`; `AboutView` reader/navigation; `PortraitHomeLayout`; shared `WarTableScene` composition | No new definite defect established in the traced paths. |
| Requisition screen and optional-pack transfer | `RewardsView` purchase/stock selection/quantity checks/feedback; `RewardCatalog`; `OptionalPackStore` resume, verification, cancellation and promotion | No new definite defect established in these paths. |
| Mode result routing | `finishTowersRewards` and FFA/Challenge/Quick result branches, duel result handling and tracker completion | A suspected false "left" telemetry report was rejected: `MainActivity.java:1174` calls `gameTotals.finish(true)` before the relevant result branches. |

## Limits and next audit workflow

This review expands coverage; it still does not certify the entire app or Warzone's upstream native engines. Generated engine loaders, native networking/rendering/gameplay internals, external billing/Play services and real-device interactions were not comprehensively audited or tested. The previously retained Campaign/Towers runtime verification gaps remain unchanged.

For subsequent source audits, start with an explicit list of new areas, trace their callers and state transitions, and report new defects separately from confirmations of the existing backlog. Record investigated suspicions that were rejected when useful to prevent relabeling them as bugs. Do not manufacture a fix for every area or use repeated pass numbers as evidence of completeness.
