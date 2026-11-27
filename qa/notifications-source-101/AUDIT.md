# Bundled notification source audit — 0.99.101

The source inventory and shared-renderer audit replace exhaustive message-by-message playthroughs, as requested. Verification is source, build and isolated shared-style component checking. No Android emulator, saved state, live multiplayer room or rare gameplay event was used in this pass.

## Inventory

inventory.json records643 matching source locations across138 files and456 actual bundled script entries read from the retained native data-pack indexes. Counts include declarations/wrappers and dynamic/localized messages; they are not643 distinct notifications. The inventory covers native console APIs, native notification cards, mission-message APIs, app feedback helpers and Android feedback entry points.

Downloaded map text and translated/formatted variants need not be enumerated separately: messages entering the same console/card renderer inherit its palette. Mission intelligence entries, objective markers, sounds, HUD counters, full native score/report/settings pages and Android/Google Play system dialogs have their respective existing presentation; they are classified in the routing audit rather than treated as floating notification banners.

## Routing and reviewed renderers

| Source family | Shared display path | Source outcome |
| --- | --- | --- |
| Native rules/mission console, research info, warnings, player/system chat | console.cpp: addConsoleMessage / info / history / getConsoleTextColor | Existing app marker forces white text and fitted black/neutral boxes in offline and multiplayer builds |
| Native role offers, map/kick votes, tips and integration cards | notifications.cpp: W_NOTIFICATION, displayNotificationAction | Main panel was already black; medium and disabled action labels still resolved to blue palette17/18. Fixed once in the shared action renderer; title/body also explicitly neutral under the same app marker |
| Native mission addMessage/hackAddMessage | Intelligence/report or objective-marker path; related textual banners use console | Existing report/marker behaviour retained; notification strings have no per-mission skin |
| Unit/truck loss, round, camera, research, save feedback | warzone-towers-notices.js -> #wt-game-notice -> battle-notifications.css | Shared monochrome surface; removed residual teal focus outline in fallback CSS |
| Command/build failures | warzone-command-pages.js notify -> inline/sidebar status or #wt-command-toast | Floating toast was missing from the shared override. Added; same message now follows the palette in every route |
| Assignment/production/design/player/Intelligence feedback | .bn-tech-error, #wt-production-feedback, #wt-design-rename-error, .wt-players-message, report status nodes | Added scoped monochrome feedback surfaces and neutral copy, including fallback page skins |
| Maze/Quick hints, radio, briefing/result, ambush markers | world/escort DOM -> shared notification CSS | Existing shared palette retained; descendants and embedded feedback buttons now explicitly inherit neutral styling |
| Command Wheel target/notice and incoming-wave feedback | #cw-notice / #cw-target / #wt-wave-incoming | Palette reviewed through the shared stylesheet; gameplay wheel selection unchanged |
| Multiplayer session/room feedback | #mp-toast / #mp-room-feedback / profile/lobby status; native MultiplayerLobbyView status | HTML feedback uses shared monochrome overrides; existing native wt-notice status guard retained |
| Android app notices, defeat caption, reward receipts, replay feedback | MainActivity.showAppNotice / BattleBriefingView / RewardReceiptView / replay panel | Existing monochrome presentation retained; app notice and defeat caption now tagged against later WarTable recolouring |
| In-game reward operation errors/success | RewardsView inGame branch -> InGameTheme | Source already selects monochrome controls/text; transaction handlers unchanged |
| OS/store/permission UI and ordinary menu pages | Android/Play services or menu page styling | Outside the in-game notification skin; not recoloured by global palette changes |

## Focused verification

- Native sources compiled and linked for all three retained engine variants. Only console/notification presentation objects are substituted; other gameplay objects, warm caches and frozen data are preserved by the build/integration assertions.
- Native-card source check covers normal, hover/action and disabled neutral colours plus neutral title/body in both source lineages. Existing action/callback/state references are preserved.
-1,512 computed-element colour checks passed across24 isolated component configurations: three phone/tablet widths, Original/Command Wheel, polished/fallback page classes and both stylesheet load orders, including nested copy and normal/disabled feedback buttons. This uses the actual application stylesheets with representative notification elements, not a live game-event test.
- Native notification-preference regression check passed: existing tip suppression remains scoped and unrelated preferences are preserved.
- Release compilation passed. The exact signed APK was checked against current notification/native payloads; frozen data hashes and all native integration assertions passed (artifact.json). No claim that every gameplay event was executed.

## Boundaries

This pass establishes source routing and shared styling coverage. It does not establish runtime visibility of every rare event. The previous multiplayer black-view issue is unchanged and was not investigated again. Prior runtime evidence remains in notifications-live-100/VERIFICATION.md; its event-by-event gaps are not relabelled as runtime passes.

Verification stopped at2026-11-26T20:58:18.318756+00:00 within the20-minute allowance. Packaging follows verification; no runtime was started.
