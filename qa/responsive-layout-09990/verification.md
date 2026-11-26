# Delivery verification — 0.99.90

Audit preceded all application edits: 27 PNG/XML captures across three measured emulator profiles, an issue/check list, and a retained pre-change source fallback. The audit and its overview are in this directory.

## Observed checks

- Wide/dense phone: 2400×1080 pixels, density440. Main and nested menus, difficulty changes, next/previous map selection, all four Rewards categories including Defences, existing saved-game rows, Survival/empty Saves, Campaign, Quick Game, FFA, Challenge, Maps search and keyboard dismissal, Guide scrolling, Hub matches/rankings, About/legal catalogue, Settings, disabled optional Play Games, updates result/Close, Multiplayer filter and mission list.
- Compact phone: 1280×720 pixels, density320. Main setup families/readers and optional Play Games; corrected pager corners, full Maps filter label and author/licence reached by scrolling. FFA group choices reflow into two rows rather than clipping labels. Both Maze actions remain visible.
- Tablet: 2048×1536 pixels, density240. Home, all main launcher families, Maps, Challenge, existing saves, Survival, Rewards/Defences, Guide, Hub, About and Multiplayer. Content is bounded rather than scaled into tall controls. Captures were visually reviewed, including a contact sheet.
- Final APK after the last Guide-only CSS correction: tablet Research/branch-note contrast captured and inspected; real first Maze briefing -> Begin Escort -> live HUD Convoy2× -> Return -> Home at the previously working density320. This is a launch/toggle/return check, not a completed wave or mission.
- Installed base.apk SHA256 matches the packaged delivery APK. Release build and vital lint completed. All compiled artwork records and native library/WASM/data records match 0.99.89; accepted Home source files are unchanged.

The full phone/tablet journeys took place during iteration. The last rebuild changed only shared CSS note/detail background colours; that affected Guide screen and the short native-game return were checked again on the exact delivery APK. See checks-final.json and installed-sha256.json.

## Fixture limitations and corrections

Only owned headless emulator-5562 was used, with retained data and software rendering. No saved-game deletion, app-data clear, seeded unit, purchase, account sign-in or public-room join was used. Existing Towers saves dated25Nov12:54 and16:51 remained present. Other emulator sessions and retained pilot data were not touched. The original display overrides (1080×2400/density320/free rotation0/fontScale1.0) were restored.

Initial installation failed for storage. Same-signer keep-data replacement plus a cold restart released space; expendable Android caches were trimmed. Cold-start System UI ANR dialogs were captured and recovered by closing System UI, with responsiveness checked afterward. Their underlying cause is unverified; no product fix for those fixture stalls is claimed.

An early uncompressed hierarchy assertion included covered Home content; it was corrected to inspect the active page subtree plus actual screenshots. A detail swipe initially started outside the inner scroll viewport; the corrected check reaches the full Maps author/licence. The disabled Play Games service reports “Play Games is off”, not the fixture's initially expected “Not connected”. At density440 the native briefing's accessibility bounds disagreed with its visible bounds, so that tap check was stopped and retried using the established density320 fixture. Failed stages and their captures remain recorded rather than being counted as passing checks.

test-budget.json retains the original3600-second cap and includes conservative allowances for recovery and manual visual review. These are budget allowances, not a claimed precise time breakdown. Testing stopped after the relevant checks; no extension was used.

## Unverified / out of scope

Physical phones/tablets, every OS/font-scale combination, every map/mission/full match, online joins/chat, account services/cloud operations and billing are not certified by these checks. The known dark emulator terrain is still visible in the native-game capture and remains unfixed. No engine or terrain fix is claimed.

This is a local test delivery. No VPS/feed, GitHub or Play publication was performed.
