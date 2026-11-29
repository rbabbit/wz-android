# VTOL controls — local test 0.99.141

Local direct-channel test APK, versionCode 95000241. No GitHub, VPS, SourceForge or Play publication. The abandoned Vanilla UI is excluded; language-only140 remains the baseline.

The shared bottom-right panel provides Select all VTOLs, ALT / Patrol and Rearm in Original UI and Command Wheel. Select first, press ALT, then tap clear terrain for a native patrol route. Repeat ALT and a terrain tap to change the route. Ordinary terrain taps move aircraft. Rearm uses Warzone's native Return For Repair shortcut, which sends VTOLs to their rearming pads and can preserve their previous patrol/attack order while rearming. Native Alt-click on an object retains Warzone's force-attack semantics.

Availability follows actual player aircraft and native factory/research state. No mode, host limit, research or production restriction is overridden. Existing aircraft remain controllable even if new aircraft production is disabled. Ground units and transporters are excluded from Select all VTOLs. Patrol/Rearm require an aircraft-only selection. No-pad feedback prevents a misleading order. Native pause, build/research/manufacturing and spectator restrictions gate the panel. Back cancels targeting, then collapses the panel.

The interface also checks VTOL factory body capacity/modules and shows production prerequisites/restrictions. This does not establish the cause of the user's earlier multiplayer production problem; that exact match was unavailable for reproduction.

All shared launchers load the same controls and read-only native capability adapter. Flight commands use existing SDL input, not unavailable mutation APIs in multiplayer's private scripting context. Native engines, .data files, host rules and downloaded signed game-data manifest are unchanged. The41 retained upstream language catalogs and English fallback policy remain; custom strings unavailable in those catalogs use English fallback.

## Focused verification

Exact r5 delivery APK SHA256: ef81620c766e2dbb8f6c9b6053f276f2914fb7b3b681ee9243e85f2921b130a8.

Owned emulator5562 only. Real private multiplayer T4 match, Original UI: normal production of two aircraft plus a ground unit; physical aircraft-only selection with All Combat suspended; two patrol destinations and actual flight; modifier release; native pad return and real depleted-ammunition refill to100%; ordinary movement afterward. Wide and compact layouts, collapse/reopen and no-pad feedback passed. The no-pad case temporarily masked the display snapshot only; native pads/rules were not changed. Ammunition was consumed through normal native force-fire in the disposable private match, not by editing unit values.

Offline Challenge, Command Wheel: external test instrumentation changed only that match's startup tech level toT4 before native main, avoiding a long research sequence. The authored Firefight map supplies factories/pads, with no starting aircraft. Two aircraft and a ground unit were manufactured normally. Physical selection, Patrol and flight, native Rearm action, normal movement, Android Back cancellation/collapse and keyboard release passed. See work/vtol-141/VERIFICATION.json for exact evidence and limits.

The automation initially missed some buttons because it used frame-relative height or stale geometry. Corrected physical taps activated the controls; no product change was needed for this fixture error. Early mock checks that assumed scripting flight APIs were available were superseded and are not final evidence.

Campaign, every downloaded map/mod, every language, spectator play and all special-mode runtime combinations were not exhaustively tested. Shared integration and capability guards were inspected; the user should verify their particular multiplayer host/map on this APK. Earlier APKs, source archives, saves and prepared states are preserved.
