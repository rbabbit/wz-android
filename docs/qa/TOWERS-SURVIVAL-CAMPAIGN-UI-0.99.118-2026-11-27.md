# Towers, Survival and Crystal Skirmish UI audit — 27 November 2026

> **Completed after explicit extension approval:** Exact delivery APK verified. Logo retained; only header Save/Menu removed; wave status/Skip Wave occupy their former right slot. Towers and both Survival maps use the Campaign wheel. Crystal Skirmish has FOUR supported menu services and NO SAVE/blank sector. The original one-hour stop was honored; the user then allowed five extra minutes and explicitly added up to thirty minutes. Only the remaining Crystal check was resumed, and testing stopped immediately on completion. The historical pending sections below are superseded by the final result at the end.

User scope: Campaign command-wheel layout for Towers/waves, Play Survival including Wave, and Crystal Skirmish. Final clarified header requirement: KEEP THE LOGO; REMOVE ONLY THE TOP SAVE/MENU BUTTONS; put live wave information on the right in their former position. Keep wave rules and Rewards. No Return-to-main-menu wheel entry.

## Evidence and issue/check list before implementation

The eight supplied screenshots, inspected in this conversation, are retained locally in work/towers-wheel-118/audit-screenshots. Their Android screenshot/share overlays are operating-system UI, not app controls. Current source was inspected before changes. An installed 0.99.117 Towers launch also reproduced the redundant Save/Menu header, six-action wheel and wave card below the header; captured in work/towers-wheel-118/117-Towers-before-update.png and REPRODUCED-117-six-action-wheel.png. That emulator displayed the already documented compressed-terrain issue; this is not a new gameplay defect.

1. Towers picker (user screenshot 194017): bundled catalog contains exactly Easy 33, Medium 32, Hard 31 = 96 maps. All use mobile.html / index.html and the shared wave HUD, not separate per-map UI implementations. Keep difficulty, map selection, saves and access gating.
2. Towers battle (193957/194005): mode fell through to standard. fullCommands accepted only Campaign/skirmish, retaining six sectors and header Save/Menu. Extend the shared layout to Towers/Survival; same seven main actions and same-position secondary menu. Keep native selection, Build, queues, research and production handlers.
3. Wave display (193957/194126): status/phase/countdown and Skip Wave came from warzone-towers-wave-hud.js, copied into cw-wave below the header; incoming unit list is separate. Move cw-wave into the right header slot, keep the native data/action source, and move incoming list just below the header. Keep pending/canSkip disabled states, enemy counts and completion logic.
4. Survival: SurvivalMapCatalog and survival/maps.json contain EMAG TDN2 and EMAG Wave, each 60 waves with 240 seconds initial prep. Both use mobile-survival.html / index-survival.html and the shared wave HUD. Wave is a Survival map, not another independent UI system. Preserve its native mode/profile/map identity, kill power and rewards.
5. Rewards shop / Crystal Skirmish launcher (194032–194036): native out-of-game shop retains parchment layout, item categories, balances, Buy controls and Crystal Skirmish launch. Moving in-game Menu must retain Rewards and conditional Satellite access; removing all original controller elements would break handlers.
6. Crystal Skirmish battle: MainActivity.launchCrystalSkirmish creates an FFA BattleLaunchSpec with map crystal-skirmish. index-ffa.html selects its bundled Centerpede preset and stable config.mode is ffa. It therefore already receives the 0.99.117 Campaign/skirmish wheel by code, but a direct Crystal Skirmish launch is required before claiming that specific battle verified. It must not acquire Towers wave UI or rules.
7. Accessibility/layout risks: maintain accessible action labels, native disabled-state authority, visible selected states, borderless chevron's 40px touch target, and header controls without logo overlap. Screenshots alone do not verify keyboard/Back/focus or native action completion; these need exact-APK checks.

## Implementation boundary

Shared command-wheel JS/CSS plus the two Towers/Survival startup entrypoints and version only. The startup change copies the established SwiftShader-only compatibility fallback to index.html and index-survival.html; it is needed for visible-terrain emulator validation and preserves hardware defaults. Native engines, maps, wave rules, rewards/prices, save data and purchase gating remain retained. No AAB, APK/feed/Play publication or app-code GitHub upload. Documentation-only memory is separately authorized.

## Focused validation plan

Exact normal demo-ad signed 0.99.118 on owned5562 only; cap including setup/recovery 20:27:49–21:27:49 UTC, stop sooner when checks complete. Validate installed hash, terrain, logo/header wave placement at wide/compact sizes, main/menu geometry, native countdown and physical Skip Wave acknowledgment, incoming list, direct Build-close-Build, research/factory/Orders/Players/Music/Help, native Save and Rewards return. Launch both Survival map identities and Crystal Skirmish, then inspect screenshots and normal Back/return paths. Catalog coverage is source-level, not a claim of 96 full game playthroughs. Preserve existing prepared data and fallbacks.

Installation recovery: the emulator had 1.8GB free but rejected an in-place update with INSTALL_FAILED_INSUFFICIENT_STORAGE. pm uninstall -k removed only the old installed package while preserving data/cache; reinstall of the same signed build succeeded. Earlier APK/source artifacts remain on the host. This fixture recovery is not a product failure.

Runtime results are recorded separately in work/towers-wheel-118/VERIFICATION.json once checks finish. No completion claim at audit/build stage.

## Save timeout found during integration

Towers Save twice reached its final browser filesystem flush and reported `Saving to storage took too long.` Wave reproduced the same issue. An external transparent timing observer recorded native persistence at 1795813242321–1795813242538ms (217ms) and the final flush at 1795813243782–1795813256625ms (12,843ms), with no storage error. The old aggregate deadline expired at 1795813256136ms, 489ms before successful final flush completion. This establishes an insufficient aggregate allowance, not a failed or full-disk write.

The scoped fix increases only the Towers/Survival Save operation's bounded total allowance from 15 to 30 seconds. It includes preparation, F7/native persistence, resume and final durable flush. Cancellation tokens, ready/purchase guards, native acknowledgement, saved/live identity and archived inventory checks are retained. Campaign/FFA save budgets and restore paths are unchanged. The first candidate APK is preserved separately; all required final integration checks must use the rebuilt exact APK.

## Fixture observations

The initial JavaScript world/HUD-ready observation can precede full native startup/input readiness. Capture the actual loaded screen and observe native loading completion before physical input. Do not interpret an ignored early fixture tap as a completed action. One TDN2 candidate run started waves before spending several minutes traversing every service; the unprepared base was defeated during Help checks, so the remaining Help-close/Save step was not a product failure. Subsequent checks move save/services before Skip Wave and reuse the same fixture. Real gameplay wave rewards in the temporary fixture remain real observations; no progress, unit, currency or purchase seeding was used.

## Crystal Skirmish restriction and corrected checks

The existing MainActivity bridge rejects Crystal Skirmish save archival, and its original Save control is absent. No Save feature was added or enabled. The 0.99.117 shared menu had nevertheless allocated a hidden Save sector, leaving a blank wedge. The final 0.99.118 menu filters that unsupported action before geometry is calculated, producing four visible services: Orders, Players, Music and Help. Towers/Survival keep their supported Save and Rewards services. The user explicitly reiterated no Save in skirmish during this check.

The initial Crystal fixture checker incorrectly required a nonempty constructor group and then attempted Save. Runtime native state had no trucks, and Save was intentionally absent. These failed assumptions are preserved in the candidate logs; they do not establish a failed native Build operation or authorize adding Save. The final check requires accepted Build opening with the available native truck state and a menu containing only supported actions. The tiny active Centerpede battle also ended during the first long inspection; subsequent checks use a brief fresh launch rather than building new units or changing game rules.

## One-hour testing stop — 21:27:49 UTC

Testing was force-stopped at the user ceiling, 21:27:49 UTC; no extension is assumed. The final installed APK passed Towers, TDN2 and Wave world/layout/visible-services checks; wide/compact Towers header checks; native Towers/TDN2 Save completion; Towers Build-close-Build; and normal Towers/TDN2/Wave returns. Earlier 0.99.118 candidates also exercised native countdown/Skip/incoming lists in all wave families, Wave Save and shared research/factory/Orders/Players/Music/Help. Their UI/native bytes were retained except for the final supported-Save filter. These are change-based observations, not 96-map or full-wave playthroughs.

One header checker initially sampled the original countdown and its 250ms copy across a one-second boundary. The geometry was correct; a stable-observation retry passed. The transient observation and retry remain in raw logs.

Remaining on the exact final APK: Crystal Skirmish's four visible menu services (Orders, Players, Music, Help), no Save/blank sector, and normal return. The final Crystal launch began before the ceiling but the budget guard stopped further reads. Source and APK bytes contain the filter; live verification is not claimed. The app/observer are stopped. An explicit request for up to five additional testing minutes is pending; silence is not approval. Final delivery packaging remains pending the required verification, preserving all prior APK/source fallbacks.

## Completed exact-delivery verification after explicit approval

The user first explicitly approved up to five additional minutes, then explicitly added thirty minutes to complete the task. Only Crystal Skirmish verification resumed. The final installed APK showed seven main actions and exactly four visible secondary services: Orders, Players, Music, Help. Save was absent, with no blank sector. The native config retained map crystal-skirmish / Centerpede / FFA-CENTERPEDE-T4, four players, three Cobra bots, Easy and disabled VTOL; no Towers wave HUD appeared. Android Back restored the main wheel, Orders opened through the supported native handler, its discreet close restored input, and normal Android Back/Return reached the Towers launcher. The actual final screenshot DELIVERY-crystal-supported-menu.png was inspected.

Testing stopped at 2026-11-27T21:33:17.251419+00:00 immediately after those checks, well before either added allowance was consumed. App/observer stopped. All raw candidate failures, corrected fixture assumptions, stable-observation retries, final checks and explicit budgets are retained in work/towers-wheel-118. No further runtime tests were run for packaging.

The exact final APK also passed Towers/TDN2 Save, Towers direct Build-close-Build/native constructor selection, both Survival native map identities and shared layouts, final visible-service menus, wide/compact Towers wave header, and normal return/input restoration in all four launched families. Earlier identical renderer/native/UI assets additionally passed native countdown/Skip/incoming lists and shared panel/service journeys before the final Save-sector filter. Native engines/maps/wave/reward rules were retained; five expected presentation/startup/save-wrapper asset changes match packaged source bytes.

Limits: 96 Towers maps are covered by the shared implementation and catalog audit, not 96 playthroughs. No full 60-wave campaign, new production/movement/steering suite, crystal purchase/Satellite-effect recertification or save-load roundtrip for these new saves is claimed. Hardware graphics were not newly tested. Existing native rules, including NO SAVE in Crystal Skirmish, are preserved.


## Frozen local delivery

APK: `Warzone-2100-Android-0.99.118-Towers-Survival-Campaign-UI-Test.apk`

SHA-256: `93c7028c10965d4e8c73a57ffe9b7b7b5104ed3dd562599077029cf6a0bacc36`

Complete source: `Warzone-2100-Android-0.99.118-Towers-Survival-Campaign-UI-Source.zip`

SHA-256: `88c4341f4fee6827b0578a075c8f6877b37e8a7ac9d4cfdf27ec0c24d5136855`

These artifacts remain local user-test deliveries. This GitHub change publishes documentation only.
