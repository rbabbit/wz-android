# 0.99.89 reported menu/crash/dialog fixes

Result: reported fixes verified on candidate-3.apk. This is a local test delivery, not a claim that the entire game is fully tested.

Reference: the user supplied 2400x1080 .88 screenshots and requested removing repeated subpage chrome while preserving the accepted Home and shared war-table skin. Current evidence: qa/menu-fixes-09989/delivery-review-1.jpg through delivery-review-3.jpg, the individual sweep screenshots, candidate3 compact captures, software tablet captures, native Maze captures and RUNTIME.json. These actual images were inspected.

## Verified findings

- Repeated Warzone banner, page-title plate, decorative header photos, large Back and four-button footer are absent from active subpages. Their layout reservation is removed. No replacement header Back was added. Home retains its approved source, bitmaps and four destinations. All APK resource records match .88.
- Main/nested delivery sweep: Campaign, Quick Game, Maze and mission selector, Multiplayer, Guide, Hub, About, Towers, Survival, all four Rewards categories, Saves, FFA, Challenge, Maps/search/keyboard, empty FFA Saves, Settings, Play Games, updates/recheck/Close and Home. Android Back returns passed. Individual screenshots and active-scene assertions back these observations.
- Defences crash was reproduced before edits and traced to RewardCatalog.get with a cleared ID. Valid preview selection and empty eligibility handling replace that path. Repeated category switches and actual row selection passed without purchases.
- Update message and actions are readable on paper; result, recheck, Close and reopen passed.
- Guide research image fills its natural responsive width without the old height cap. Empty Saves no longer reserves its detail panel. Maps Saves/Refresh remain visible in the body.
- Compact 1280x720 screenshots show complete Towers/Quick Play controls; Maze lower reader actions are reachable. Actual 2048x1536 tablet Towers/Guide and 2400x1080 phone captures passed after fixture recovery.
- Exact installed APK SHA256 matches the delivery candidate. Real Maze briefing, Begin Escort, live Convoy 2x and Return/Home passed.

## Fixture recovery and limits

The original host renderer stalled with Android renderer/WebView display-callback input-focus ANRs during repeated display overrides. No app code fix for that platform behaviour is claimed. The failing fixture was stopped, only owned emulator 5562 was gracefully shut down, userdata/encryption were backed up offline and the same AVD/data were cold-booted with SwiftShader without snapshot load/save. The final responsive/native/menu checks then passed on the same APK. Original display overrides/density/free rotation/font scale and persistent AVD configuration are preserved; diagnostic runtime GPU is SwiftShader. Other emulator sessions and existing releases/saves were not changed.

The known dark emulator terrain remains. Full matches/all maps/all 15 Maze missions, replay playback, external account/billing/purchases and physical devices are outside this focused check. Existing minor typography remains: the compact Medium choice can ellipsize and the Maps attribution line is at the lower edge. These do not obscure the primary Play/setup actions.

Timed emulator stages, including install failures and fixture recovery, total 1592.13 seconds of the user-approved1800-second extended budget. Earlier failed fixtures are retained and distinguished from the final passing sweep. No seeded gameplay state or new instrumentation was used.


## 0.99.90 responsive menu repair

Audit-first native layout refactor, approved Home/artwork retained. See `qa/responsive-layout-09990/audit.md` and `verification.md` for profiles, observed checks, fixture failures and scope limits. Exact installed APK hash verified after the final Guide contrast and Maze launch/toggle/return check. Known dark emulator terrain remains. Local test delivery only; no publication.


## 0.99.91 compact footer

Approved Back plus centred Strategy by Design added to shared subpage rail without changing its height or content bounds. All menu/nested footer routes and compact/tablet spot checks recorded in `qa/footer-09991/verification.md`. Exact installed APK hash verified, local test delivery only.


## 0.99.92 loading and in-game chrome

final result: passed (observed visual presentation scope). Approved mock and exact APK compared in qa/loading-09992/delivery-proof.jpg. War-table loading artwork retained, live status/activity; uniform scaling across wide/compact/tablet. Monochrome in-game Return and Rewards drawer inspected. Five mode journeys reached gameplay; coverage limits and fixture corrections explicitly recorded in qa/loading-09992/verification.md. No claim of exhaustive Campaign/Challenge/Duel/live-multiplayer or terminal-result testing.


## 0.99.93 Maze narration and punctuation

final result: passed (observed briefing/subtitle layout scope). Exact installed screenshots in qa/maze-voice-09993/delivery-proof.jpg retain monochrome in-game presentation. Full-stop copy and Begin fit wide/compact/tablet viewports. Narration functional checks and explicit later-gameplay/audio-listening limits are in qa/maze-voice-09993/verification.md.
