# Campaign menu, introduction and narration — 0.99.111

Campaign Command Wheel now contains Menu alongside Build, Manufacture, Patrol, Units, All Combat and Research. Opening Menu replaces that disc in the same bounds with Save game, Orders, Players, Music and Help & controls. There is no Return-to-main-menu wedge. X or Android Back in the secondary wheel restores the main disc. Header Save/Menu are hidden in this Campaign wheel mode. Existing native handlers, permission checks, footer shortcuts and ordinary Android Back navigation remain authoritative.

Campaign setup's right panel contains the user's full THE PROJECT introduction, mission list, Alpha/Beta/Gamma descriptions and closing message. NASDA is expanded at first mention. The existing native scroll panel keeps the full text reachable while the footer and video-readiness policy continue to work.

The exact supplied `The_Project_Introduction.ogg` is bundled as `app/src/main/res/raw/project_introduction.ogg`. It starts once per opening of Campaign setup. First touch anywhere, including text, artwork, scrolling and buttons, stops/releases it. Button actions also stop it for accessibility activation. Key input, focus loss and detach stop it. Reopening creates a fresh playback; resuming a page whose narration was dismissed does not restart it. The clip is not looped, and completion releases the player and audio focus. The decoded duration observed on Android was 33,397 ms.

## Renderer compatibility

Campaign's startup configuration now detects a renderer containing `SwiftShader` and writes `textureCompression=0` when recreating native configuration. This is the narrow fallback established by the retained terrain diagnosis. Other renderers keep the native compression choice; detection failure retains existing behaviour. A temporary probing WebGL context is released after inspection.

This fallback is in `warzone/index-campaign.html` only. It does not establish a general fix for the other engine entry points. Original UI receives no Command Wheel stylesheet or menu changes; its Campaign renderer also benefits from this narrow startup fallback.

## Delivery and evidence

This is a local normal-channel, demo-ad test APK with the retained signing identity and complete matching source. No APK/feed/site/GitHub app-code/Google Play publication or AAB is part of this work. Preserve 0.99.110 and earlier APKs/source archives and all original saved/prepared data.

The final installed APK SHA-256 is `e6305bde9892df245cdf4a1339e4afe06a09cea37d1dfea860756217e6662346`. Its bundled narration bytes were compared with the user's original file. Android resource optimization renamed the packaged entry to `res/sI.ogg`; use the recorded content hash rather than assuming the source resource filename survives APK packaging.

Curated scripts, screenshots and state observations are in `work/campaign-wheel-111/`. Read `VERIFICATION.json` and `DELIVERY.json` for the completed delivery status. The initial pre-edit source is retained in `before-edit-source.zip`. The accepted image pair is recorded by the session; the final requested correction removes Return and uses five secondary wedges.

Verification used only the owned 5562 emulator with the retained temporary clean userdata override and WebView 158. Campaign videos were obtained through the normal in-app download. The first Campaign mission and its normal units were used; no gameplay/progression seeding was performed. A normal Campaign archive prepared through the new Save action was reused for the final build's load/continuation checks.

Observed checks include native Campaign save/load, seven/five wheel geometry, matching wheel bounds, removal of duplicate header/side menu controls, repeated X/Back restoration, Orders/Players/Music/Help handlers, native Music preference ON/OFF, Build/Manufacture/Research/Units entry points, native All Combat selection IDs, Patrol targeting, ordinary constructor selection/movement and arrival at the intended tile, and the full introduction scroll. Main/menu layouts were inspected at 2400×1080 and 1280×720. Narration's start, advancing playback position, fresh reopening, stop on interaction/navigation/focus loss and natural completion are checked through an external read-only native observer.

The headless emulator has host audio disabled. Native decoding, playback position and player lifecycle are verified; physical speaker output has not been listened to. This is not a long production, mission-completion or physical-device test. The untouched Help search keyboard path was attempted but not verified; do not count a tap on its label as a keyboard pass.

## Reuse these QA lessons

- Read `docs/qa/TERRAIN-RENDERING-AND-TEST-WORKFLOW-2026-11-27.md` before fixture work. Do not repeat the terrain investigation, WebView downgrade attempts or failed disk expansion approaches.
- The external observer evaluates code from the game iframe with `window` and `document` rebound to the host. Use explicit `window.innerWidth`/`window.innerHeight` for host coordinate conversion; unqualified globals can still resolve to the iframe and send taps off-screen.
- Some HTML controls have native accessibility/button proxies. Prefer their actual native labels and bounds. Read Android `musicState()` for the effective music preference; the child JavaScript `WarzoneMusic.enabled` value can be stale.
- Research is mounted in the game document, while several other panels are in the host. Inspect the owning document or use actual Android Back/native accessibility controls instead of repeating a missing host-only selector.
- Native command snapshots expose integer tile coordinates. For a model hit, verify its actual native position or tile centre. The prepared constructor was at world `[1216,6464,2]`, not tile corner `[1152,6400,0]`. After correcting the fixture point, selection, a native move order and arrival at tile `(12,50)` with idle order were observed.
- Confirm physical screen size and actual WebView bounds. The 1280×720 fixture reported a CSS viewport around 1063×598 due to app scaling; a guessed CSS-width threshold below 1000 was an invalid fixture assertion. Inspect real labels, clipping and hit regions.
- Distinguish invalid fixture assertions from product failures. The two early Music assertions read the wrong state source; native preference checks passed afterward. Resource-path and document-owner assumptions were corrected without app changes. Retain this history in the evidence instead of presenting those attempts as product regressions.
- The one-hour ceiling began at 15:51:42 UTC on 27 November 2026 and ends at 16:51:42 UTC, including setup/recovery. Added user requests kept the same ceiling. Stop as soon as relevant checks are complete; no unanswered extension can authorize more testing.

The external probe reads the native narration player through reflection for QA. It is not compiled into or shipped inside the game APK. Do not include probe APKs/classes, userdata disks, raw native saves, keys or caches in the source delivery.
