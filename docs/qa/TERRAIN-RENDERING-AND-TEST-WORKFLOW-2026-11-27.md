# Terrain rendering diagnosis and test workflow — 27 November 2026

> **0.99.153 Build grid, 2026-12-01:** Quick Game’s flat-grey physical battlefield was also reproduced on the preserved152 app code/assets, using a diagnostic copy with only the manifest versionCode changed for an in-place comparison. A launch with zero thumbnail requests also reproduced it. A direct canvas capture contained textured terrain while the physical screenshot was grey. This does not establish the lower-level cause. Do not attribute that existing Quick symptom to the new thumbnails, or repeat the context-buffer, compression-argument and WebView-layer experiments as if they were proven fixes; they were excluded from delivery. Evidence: `work/build-grid-153/BASELINE-CONTROL.json`, `BASELINE-RENDERING.json`, `baseline152-quick.png`, `quick-no-preview-control.json` and `r13-native-canvas.png`.
>
> Maze was a separate regression: its new Android picker overlay blanked the battlefield. Keeping the tiered picker in its original browser control path restored the large grid and visible terrain. Tiered Info now uses the cached authentic native stat picture with native report text/availability/close requests; the separate rotating viewport had a blank model after the large catalogue. Other Intelligence flows remain unchanged. Final focused evidence belongs to `work/build-grid-153/VERIFICATION.json`; this record alone does not certify the APK or the whole game.
>
> MP observer lesson: native snapshot/HUD flags and a changed logical viewport can arrive before Android presents the physical window. The external QA now waits for the game phase, hidden loading cover and an actual detailed screenshot, including after emulator display-size changes. Preserve the failed captures and fixture resolutions separately from product failures. No app renderer changes were made for these presentation barriers. All work remained local; publication was not authorized.


> **0.99.118 extension:** The same narrow SwiftShader startup fallback is now also applied to Towers/Quick's `index.html` and Survival's `index-survival.html`. Read [the Towers/Survival audit and exact-APK record](TOWERS-SURVIVAL-CAMPAIGN-UI-0.99.118-2026-11-27.md) before repeating renderer diagnosis. Native engines, hardware compression defaults, map data and prepared saves remain retained. Runtime observations and limits belong to that delivery record.

> **Latest, 0.99.117:** The verified Campaign SwiftShader-only startup fallback now also covers FFA, downloaded Maps and Challenge through `index-ffa.html` and `index-challenge.html`. All three exact-APK launches reported the software renderer, effective `textureCompression=0`, and visibly textured terrain. See [the shared in-game UI and renderer-parity record](SKIRMISH-CAMPAIGN-UI-0.99.117-2026-11-27.md). Reuse the ready fixture; do not repeat the compressed-array investigation. Hardware renderer defaults remain governed by the existing native choice; physical hardware was not newly tested. Older “not implemented”/“other entry points unchanged” statements below describe their historical stage.

> Local update for 0.99.111: Campaign now has a SwiftShader-only uncompressed-terrain fallback in `warzone/index-campaign.html`. Effective `textureCompression=0` and visible Campaign terrain were observed on the exact normal APK. Other entry points were not changed. The sections below retain the original 0.99.110 diagnosis and failed settings-only attempts; read `README-CAMPAIGN-MENU-0.99.111.md` and `work/campaign-wheel-111/VERIFICATION.json` for the newer Campaign checks. This local update does not imply a GitHub app-code publication.


Read this before further Warzone renderer investigation, emulator recovery or gameplay QA. The user requested this record so future work reuses the findings and avoids wasting time and credits.

## Original 0.99.110 conclusion (historical; superseded above)

**The compressed terrain texture-array path renders black on the owned emulator's SwiftShader graphics backend. Disabling texture compression restores visible terrain.** This was reproduced with Quick Game / Greenhaven using a controlled diagnostic APK, then confirmed by returning to the normal APK with compression enabled and observing black terrain again.

**A permanent compatibility fallback has NOT been implemented or delivered.** The exact defect inside the WebGL/ANGLE/SwiftShader compressed-array implementation has not been traced further. The evidence isolates the failing rendering path; it does not establish that all physical phones are affected, or prove which lower-level component contains the defect.

The normal 0.99.110 APK was restored to the temporary emulator after diagnosis. Its terrain remained black. A later attempt to disable compression through the persisted native configuration failed because startup replaces that configuration. Do not describe the fixture as fixed or visually verified.

This GitHub update is documentation only. It does not authorize publishing current app code, APKs, a VPS feed, an AAB or a Google Play release.

## Confirmed evidence

1. On normal 0.99.109 and 0.99.110, the menus rendered. Units later appeared and had native attack orders/positions, while the terrain was black. This preceded the 0.99.110 speed change.
2. The GPU received terrain draw calls. The context was not lost, and the observed draws/uploads did not report WebGL errors. A lack of GL errors did not establish correct rendering.
3. External, temporary shader probes showed that a solid-colour terrain fragment rendered over the ground geometry. A lightmap-only probe rendered the lighting. Direct terrain texture sampling remained black. These were diagnostic substitutions, not delivery changes or normal-gameplay passes.
4. The normal compressed upload record identified these texture arrays:

   | Array | Format | GLenum | Dimensions at mip 0 |
   | --- | --- | --- | --- |
   | Ground | `COMPRESSED_RGBA_ASTC_4x4_KHR` | 37808 / `0x93B0` | 512 × 512 × 8 layers |
   | Terrain decals | `COMPRESSED_RGBA8_ETC2_EAC` | 37496 / `0x9278` | 128 × 128 × 78 layers |

5. A diagnostic APK added only `--notexturecompression` to the engine arguments. Comparing its APK entries against the normal 0.99.110 APK found exactly one changed entry: `assets/warzone/index.html`.
6. With compression disabled, both arrays uploaded as uncompressed `RGBA8` (32856 / `0x8058`) and screenshots showed grass, roads and cliffs on the same Quick Game map. No artificial terrain images or seeded gameplay were used.
7. Returning to the original APK with `textureCompression=1` reproduced black terrain. This completed the normal / diagnostic / normal comparison.

Renderer string: `Android Emulator OpenGL ES Translator (Google SwiftShader)`.

The symptom occurred with cached Android System WebView 159 and 158. Merely changing between those providers did not resolve it. This does not rule out interaction between WebView and the graphics backend.

## Why a saved emulator setting did not fix it

In the local 0.99.110 source, inspect `app/src/main/assets/warzone/index.html`, in `constructWZModuleConfig`, inside the `removeRunDependency` wrapper for `persistent_warzone2100_config_dir` (approximately lines 1310–1341).

After IDBFS restores the saved configuration, this startup handler:

- Reads the previous configuration, retaining selected audio levels.
- Deletes the native `config` file.
- Recreates it from `touchConfig + graphicsConfig + musicConfig`.
- Sets `terrainMode=1`, `terrainShadingQuality=512` and `textureSize=2048`, but does not preserve `textureCompression=0`.

Consequently, compression defaults back to enabled at the next launch. A successful `FS.syncfs` callback for a manual settings change is insufficient: re-read the effective setting after the next native startup and inspect the screen.

The diagnostic command-line argument survives this configuration rewrite and disables compression before renderer format selection. That is why the diagnostic APK worked while the persisted-settings attempt did not.

For a future authorized implementation, investigate a compatibility fallback at the actual startup/renderer selection point. Do not blindly disable compression on every phone, assume an advertised extension guarantees working rendering, or claim a permanent fix from the diagnostic APK. Review memory/performance implications and verify the exact eventual delivery APK.

## Reusable fixture and safety boundaries

- Actual checkout: `C:/timerApp/fresh-github-0994-20261119`.
- Local branch and GitHub documentation branch: `codex/release-0.99.94` in private `rbabbit/wz-android`.
- The checkout has many unrelated uncommitted app and historical QA changes. Never reset it, stage everything, or publish those changes as part of documentation work.
- Operate only owned `emulator-5562`, AVD `Warzone_Help_QA_220604`. Do not operate the user's 5558 session, retained 5560 data or physical phone.
- The current fixture uses the temporary clean disk override at `work/quick-services-109/temporary-userdata.img`. It is not the original retained game data. Original userdata, its backup, previous APK/source deliveries and saved/prepared states must remain preserved.
- Emulator launch used `-no-window -no-audio -no-snapshot-load -no-snapshot-save -gpu swiftshader_indirect -memory 4096` with the temporary `-data` override. Never reuse the creation script blindly: it asserts the temporary disk does not already exist.
- Last relevant diagnosis viewport was 2400 × 1080, CSS viewport approximately 1200 × 540. `wm size reset` returned the physical size 1280 × 2856 and produced an unsuitable layout during this session. Check actual viewport/orientation before calculating coordinates. The override was returned to 2400 × 1080.
- Last provider was `com.google.android.webview` 158.0.8127.2. The temporary fixture's initial provider 134.0.6998.135 lacked the required SharedArrayBuffer support and blocked native startup. Distinguish this earlier startup failure from the later compressed-terrain rendering failure.
- Cached providers: `C:/timerApp/candidates/play-store-0.86-20261116/runtime-fixture/system-components/webview-159-from-existing-fixture.apk` and `C:/timerApp/_backups/warzone-help-qa-runtime-20261102/webview-158.apk`.
- Installing 158 over 159 with `adb install -r -d` failed with `INSTALL_FAILED_VERSION_DOWNGRADE`. The temporary fixture was changed to 158 by reverting WebView system updates and installing the cached provider. Do not repeat the rejected downgrade command.
- Earlier disk expansion attempts failed: Windows raw image conversion errored at 2 GB and `-partition-size` rejected values above 2047 MB. Preserve original disks; do not repeat these approaches without new evidence.

The observer is separate instrumentation, not part of the delivery APK: `qa/command-wheel-09997/probe/wheel-probe-signed.apk`, launched with `am instrument -w com.rbabbit.commandwheelprobe09997/.WheelProbe`. Helpers are `work/quick-services-109/live109.py`, `work/quick-speed-110/observe.py` and `qa/war-table-09985/ui.py`.

Observer evaluations sometimes return null or time out during page loading/native initialization. A null result does not establish that a hook ran. Wait on a valid native snapshot/explicit hook result. Inspect the activity when the observer reports no resumed activity. Do not issue repeated Back presses without checking which screen is active: one closes a picker/wheel, another may open a return prompt or leave the app.

## Local evidence inventory

Evidence is retained under `work/terrain-diagnosis-110/` in the checkout. These paths are local references; this documentation update does not upload the raw folder, APK, emulator data or native saves.

| Local evidence | Meaning |
| --- | --- |
| `FINDING.json` | Current conclusion, source-reset cause, limits and actual final fixture state |
| `normal-compression-enabled-again.png` | Black terrain after returning to the original APK with compression enabled |
| `normal-compression-enabled.json` | Normal arguments, renderer, native state and compressed uploads |
| `diagnostic-compression-disabled.png` | Visible grass, roads and cliffs in the one-argument diagnostic APK |
| `uncompressed-control.json` | Uncompressed RGBA upload record from the successful diagnostic |
| `control-diff.json` | APK entry comparison: only `assets/warzone/index.html` changed |
| `diagnostic-build.json` | Diagnostic APK identity and scope |
| `index-before.html` | Preserved launcher source before the temporary diagnostic edit |
| `solid-terrain.png`, `lightmap.png`, `ground.png`, `decal.png` | Temporary shader isolation probes; not normal-gameplay results |
| `normal-apk-uncompressed-result.json`, `normal-apk-fixture-corrected.png` | **Failed settings-only attempt.** Despite the historical filenames, effective compression was 1 and terrain remained black. Do not count these as a passing fix. |

Some reload-based controls failed because reloading the game iframe lost its Quick Game initialization. The native screen explicitly reported that the Quick Game interface did not initialize. Those runs are invalid controls, not evidence of a new gameplay defect. The successful comparison used a properly built diagnostic APK and normal Quick Game launch.

The temporary diagnostic edit was restored byte-for-byte in the checkout. The normal delivery APK was restored both on the emulator and at `app/build/outputs/apk/release/app-release.apk`. Do not distribute `DIAGNOSTIC-ONLY-110-no-texture-compression.apk` as the user's normal build.

## Exact artifact identities and existing verification

Normal local test APK: `C:/Users/punke/Downloads/Warzone-2100-Android-0.99.110-Quick-Speed-Test.apk`.

SHA-256: `a3ef74d878b484f10feaddf1ce685ab04d09235305a8ee3b70baea331cc8ecc8`.

Matching complete source: `C:/timerApp/releases/Warzone-2100-Android-0.99.110-Quick-Speed-Source.zip`.

SHA-256: `4f2144bbaa87de87480984851c32ecd4c1d1431d5b6e0dd5a913d9ee4eb0b345`.

Diagnostic-only APK: `work/terrain-diagnosis-110/DIAGNOSTIC-ONLY-110-no-texture-compression.apk`.

SHA-256: `c21534b1c0f30179dcf6b6bcbb08453dea59515a297d782636a48c303f5095f4`.

The normal 0.99.110 change replaced Rewards/crystals in the Quick Game Command Wheel submenu with Speed 1×/2×, retaining Save and Music. Other modes and Original UI were outside that change. Native single-player time compression drives movement, combat, spawning and countdown from one engine clock. It uses the standard reset shortcut followed by three speed increments to select 2×; input modifiers are released afterward.

Already observed on the exact normal APK:

- JavaScript syntax, release compilation and retained signing identity passed. The installed APK hash matched the delivery file.
- Menu screenshots showed Save, Music and Speed, with no Rewards wedge; 2× had the amber selected state.
- Clock samples measured 1.9896 and 1.9969 game seconds per real second at 2×, and 1.0202 at 1× (`work/quick-speed-110/rates.json`).
- The countdown moved from 27 to 21 seconds while native game time changed from 3702 to 9202 ms. Normal first-wave spawning produced five MG scouts.
- Back and X restored the main wheel. Repeated speed changes were accepted.
- A second Save action returned success, and Saved Games visibly listed Greenhaven / Level 1 / Wave 1 with Load and Delete. An earlier save did not appear; do not silently convert that attempt into a pass.
- Music opened its track panel with active controls.

Still unverified: full visual movement on the normal delivery APK with a lasting renderer fallback, audible playback (`-no-audio` was used), the complete native archive save/load/delete round trip and restoration of all wave/HQ/defence/timer state. The 0.99.109 services handover also left these incomplete. A diagnostic rendering pass does not fill in those delivery-APK gaps. Existing compact-header overlap was observed in the smaller viewport and was not fixed in this diagnosis.

The current local implementation is newer than the app code published on the documentation branch. Source paths above describe the local 0.99.110 checkout. A documentation-only push must not imply that implementation has been published.

## Workflow for the next authorized development or QA task

1. Read this record and the relevant handover before installing, rebuilding or recovering anything. Confirm what the user actually authorized. A stop/no-work instruction remains binding until resumed. Documentation authorization alone does not authorize app changes or more gameplay testing.
2. Write a short issue/check list before edits. Separate the reported product issue, known fixture failures, existing regressions and unverified paths. Reproduce on an actual screen and inspect relevant source first.
3. Reuse one owned fixture and prepared native states. Before a long run, verify the APK hash, renderer/provider, actual viewport, visible terrain, native positions/IDs, reachable sites, save readiness and input restoration. No full gameplay pass should start with an unexplained black battlefield.
4. Diagnose at the failing layer. If menus/units render but terrain does not, inspect draw calls, texture arrays and effective startup settings. Use one controlled variable and a normal/control/normal comparison. Do not keep changing WebView versions, resizing disks or relaunching the same stalled fixture without a new hypothesis.
5. Inspect settings overrides before trying persistence. Here the launcher recreates the configuration after IDBFS loads. Re-read effective settings after startup; do not infer success from a file write or sync callback.
6. Label diagnostic builds/states explicitly, record the one intended difference, compare actual APK entries and keep the normal fallback. Restore temporary source edits and normal build outputs afterward. Never overwrite earlier deliveries, original userdata or prepared saves.
7. Wait on observable state: a native snapshot, completed production, actual movement, hook acknowledgement or changed saved file. Avoid fixed travel/production assumptions. Check the visible screen before navigation/input recovery. If a fixture repeats the same failure, stop repeating it and change the approach.
8. Keep tool output focused. Use `rg -l`, targeted files or `--max-columns` when searching bundles; exclude minified engine/Three.js files unless needed. Do not dump multi-megabyte minified lines or repeatedly read the same large history. Record a useful finding once and reuse it.
9. Test related changes together, use focused regressions after each group, then perform the required integrated checks on the exact delivery APK once stable. Reuse units rather than rebuilding a large setup. Disclose seeded fixtures accurately. Do not rerun unrelated passing suites without a reason.
10. A test allowance is a ceiling, not a target. Count setup/recovery against it. Finish when the relevant checks pass. At the cap, stop and state exactly what remains; an unanswered extension request is not approval.
11. Report cause, evidence and remaining uncertainty. Do not repeatedly restate a symptom as if it were a diagnosis, call a suspected fixture problem confirmed, or say the fixture is fixed before the effective setting and screen agree. Build/script passes do not establish visual/gameplay success.
12. Preserve the initial fallback and package the normal APK plus complete matching source after the required checks. Keep diagnostic verification separate. Publication remains gated by the user's approval of the exact tested build; GitHub documentation permission does not publish app code or artifacts.

## First action when renderer work is next authorized

Implement and verify the compatibility fallback at startup, accounting for the configuration rewrite. Start with the smallest meaningful renderer check on the preserved owned fixture. Confirm visible terrain on the exact intended delivery APK before resuming the outstanding visual movement and save/load checks. Stop once those relevant checks are complete; do not repeat the entire investigation recorded here.
