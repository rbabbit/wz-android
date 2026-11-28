from pathlib import Path
import json,datetime,shutil
R=Path.cwd();Q=R/'work/mp-polish-124'
readme='''# Multiplayer browser, waiting room and shared wheel — 0.99.124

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
'''
(R/'README-MULTIPLAYER-POLISH-0.99.124.md').write_text(readme,encoding='utf8');docs=R/'docs/qa/MULTIPLAYER-POLISH-0.99.124-2026-11-28.md';docs.write_text(readme,encoding='utf8')
a=R/'AGENTS.md';a.write_text('''## Multiplayer browser/room/wheel — 0.99.124

Read README-MULTIPLAYER-POLISH-0.99.124.md and its docs/qa record. Explicit Refresh must invoke refresh(), never freshness-gated resume(). Hide empty deliberately shows only confirmed positive advertised counts (unknown is not declared zero; AI may count). Retain JS/native filter parity. Browser tools are footer-only with the scoped wide-footer layout; Home remains unchanged. MP uses the Campaign seven-sector main wheel, supported-only same-position menu and map summary retained across native loading; do not bypass native spectator/defeat restrictions. Shared extra radar border-image is removed, North/native radar retained. MP SwiftShader-only fallback matches other launchers. Reuse owned5562 and private host with persistentTTY (stdin EOF terminates fixture). Local124 demo-ad APK/source tested >20min; no uploads/publication approval. See recorded fixture failures; never count a recursive fetch observer or a defeated player as a product success/failure.

'''+a.read_text(),encoding='utf8')
qa='''# Multiplayer124 design comparison

final result: passed

Targets: compact approved mock exec-dbe79326-a108-48d2-822b-3e34ed384c6c.png, Quick Chat-open mock exec-fcb17952-4abe-47b3-b838-8915b453fa18.png, gameplay mock exec-18638be4-2e97-4412-8b3c-c0a54c8ec504.png. Actual screens: work/mp-polish-124/final-room.png, quick-chat.png, compact-room.png, final-mp-main-wheel.png, final-mp-menu-wheel.png and delivery-browser.png.

Combined comparison inputs room-comparison.png and game-comparison.png were opened and compared. The actual map, native players and randomly chosen original artwork differ deliberately from sample EMAJ data; no visual claim is made about identical terrain/camera/player names. Emulator top inset is excluded for comparisons. Content is fitted proportionally, not warped.

P1 findings repaired: old flat oversized cards/overflow controls -> compact real artwork/icons with Ready/Leave visible in normal and800px compact CSS viewport; footer Hide empty label clipping -> explicit native width reservation; old MP menu/main layout -> shared Campaign wheel; missing map title during match load -> retained summary; unsupported blank Help sector -> supported targets only; extra radar frame -> no border/background with North retained. Post-fix captures and native checks are recorded in checks.jsonl and final-game-layout.json.

No remaining P0/P1/P2 within authorized UI scope. P3 differences: existing production paper/plate textures have a warmer tone and different edge wear from generated mock; compact control typography and vertical density vary responsively. Five existing original artworks are rotated per entry, so the reference tank is not fixed. Physical-phone appearance remains unverified. The native minimap camera footprint remains, as requested only the added outer container was removed.
'''
if (R/'design-qa.md').exists():shutil.copy2(R/'design-qa.md',Q/'previous-design-qa.md')
(R/'design-qa.md').write_text(qa);(Q/'design-qa.md').write_text(qa)
print('Delivery and visual QA records written')
