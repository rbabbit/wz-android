# Multiplayer browser, waiting room and shared wheel — 0.99.124

Local normal demo-ad APK, versionCode95000224. No publication/feed changes.

Changes:
- The browser's Player name /12max, Hide empty and Refresh are in its footer.
- Explicit Refresh calls a new directory GET instead of the freshness-gated resume handler. Loading disables the native control; failures retain the last list with a truthful error and allow retry.
- Hide empty uses the same positive confirmed-count predicate in JS and the native Java model. Zero and unavailable counts disappear while enabled; disabling it restores all entries. Counts remain the official advertised slots, potentially including AI; no human occupancy is invented for omitted counts.
- The room uses existing aged-paper/olive artwork with compact Map/Options icons, TA/S1 selectors, wordmark plus ellipsized map title, right roster, hidden-on-demand top composer, native Quick Chat and visible Ready/Leave. Backgrounds retain the five originals and no-immediate-repeat policy.
- MP now shares Campaign's seven-sector main wheel and same-position menu. Unsupported Save/Help sectors are omitted. Orders/Players/Music/Return retain their existing handlers and authority. The separate header Menu is hidden; map title/count survives native match loading. Spectator/defeated-player order restrictions remain enforced.
- The added radar border-image frame is removed from the shared UI across modes. Actual native radar and floating North marker remain. Native radar's camera footprint is retained.
- MP now applies the already-established SwiftShader-only uncompressed-terrain fallback. Hardware/native defaults remain unchanged when detection is unavailable or does not report SwiftShader.

Verification:
Owned emulator5562 only; retained12GB Warzone_MP122_QA fixture and external instrumentation. Real unlisted desktop4.7 host, stock Sk-Mountain, three CobraAI. No seeded units or progression. Long-name overflow used a disclosed temporary UI-only snapshot, restored immediately.

Focused verification ran from17:03:49UTC to after17:40UTC on28Nov2026, exceeding the requested20min minimum. The final installed APK SHA was checked again after the final integrated browser -> room -> live game -> browser journey. Real directory Refresh succeeded twice on that final build, including with Hide empty enabled; on/off restored rows. Team/slot changes and Quick Chat were host-confirmed. Typed chat, IME Send, retained drafts, normal/compact Ready/Leave, direct touch Quick Chat scrolling, roster/panel returns and artwork re-entry passed during scoped iteration. The final build repeated browser/filter, team/slot, native Quick Chat, map preview, live game title/wheel/terrain, physical Build-close-Build/Manufacturing/Research, menu Back and Return/Stay/Return checks. Home source hash, native engines and frozen media are unchanged.

Fixture incidents (not product passes): the first private host exited on closed stdin; relaunched with persistentTTY. One observer timed out while the page reloaded on return; the browser subsequently restored. A late Build test ran after native defeat/spectator transition; disabled correctly and was repeated successfully while active. One directory counter expected exactly one request while automatic recovery also fetched; a subsequently re-run global fetch wrapper recursed. That instrumented response was discarded; a clean lexical wrapper on a fresh page recorded two actual successful manual requests on the final APK. All original failed observations remain in work/mp-polish-124/checks.jsonl with this classification.

Limits: physical phones/public-opponent matches were not tested. The global radar CSS removal was observed live in MP; other modes were not replayed solely for this shared style change. Native stock map alignment/path warnings were observed; no UI/runtime error or join failure remained in the final journey. This is not a claim of complete multiplayer gameplay testing.

User must test/approve this exact build before any APK/feed upload. No GitHub/VPS/SourceForge/Play publication performed. Preserve123 and previous deliveries/saves.
