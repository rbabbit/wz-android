# Compact FFA —0.99.102

Selected target: first displayed mock exec-ade907d2-7d8f-4d75-b525-1c78fe989c4e.png, copied as selected-mock.png. Native Android implementation reuses existing artwork, font and map assets.

## Implemented
Compact header groups for Maps/Challenge/FFA Saves, Originals/2/3/4-player filters and difficulty. The header wraps by available width. Real preview uses43% of the two-panel content width; difficulty/filter controls are removed from the papers. Right panel retains real metadata, description, wins, daily-ad explanation and best time. Start/ad action is a modest right-aligned224dp control. Footer, swipe/arrow handlers, filter/difficulty state and access/launch callbacks remain.

A scoped WarTableScene.pageWithToolbar entry point supports this custom header; existing page callers keep their original FlowRow. No native engine or notification changes in this task.

## Observed checks
- Reproduced original busy layout on owned5562 before edits (baseline-ffa.png).
- Candidate1 installed/hash matched the completed build. Actual controls passed: Easy/Medium/Hard selection, all four map groups, previous/next selection and synchronized map details.
- Candidate2 fixed the dark Difficulty label. Actual Saves, Maps and Challenge opening/return passed. Actual EMAG view captured at2400x1080 in delivery-final-initial.png. Compared with selected target in reference-vs-implementation.png.
- Tablet density change exposed a real clipped FFA Saves button because child pixel widths were retained. Candidate3 now recalculates header child widths, margins, gap, row height and difficulty-label width from current display metrics on measure.
- Candidate3 release build, current-build SHA-256 match, APK signature and retained native/notification payload checks passed.

## Remaining verification gap
Candidate3 could not be installed in the owned emulator: INSTALL_FAILED_INSUFFICIENT_STORAGE with1.4GB available. General cache trim did not release sufficient space. Root access was unavailable. A temporary storage-threshold attempt was reverted in finally; a cache-only package cleanup timed out. No game data, saved states or previous releases were deliberately deleted. No emulator reset or filesystem expansion was performed.

Consequently the final resize fix has source/build verification, but final exact-APK phone/tablet screenshots are incomplete. Earlier compact/tablet captures must NOT be counted as a final layout pass: initial resize returned Home, and tablet-ffa-preview.png shows the defect before candidate3. No gameplay/ad execution test was completed for this layout-only change. Do not label this fully verified.

Initial testing was capped at10 minutes; user then approved continuation after a3-minute extension request. Device work stopped within that extension. Existing display override1080x2400/density320/free0 was restored as cleanup. Final emulator application install remains incomplete, with its data retained from uninstall -k. Only owned5562 was operated. No publication, AAB, GitHub or feed changes.
