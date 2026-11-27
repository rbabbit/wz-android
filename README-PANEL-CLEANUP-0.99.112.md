# Command Wheel panel cleanup — 0.99.112

Local normal-channel test APK, demo ads, retained signing identity. Version code 95_000_212. No GitHub app-code, APK, VPS/feed, AAB or Google Play publication.

## Requested behaviour

The redundant stack-icon Menu button was injected by `panelChrome()` in `warzone/ui/command-wheel.js`. Its construction, parent-navigation callback, label refreshes and obsolete Quick-only hiding rule have been removed from the application source. The genuine main wheel Menu action remains available.

The shared panel close control is now the regular Phosphor `caret-down` icon, rendered at 14 CSS pixels inside an invisible 40 × 40 CSS-pixel target. It has no visible box, border, fill or shadow. A keyboard-only focus outline remains. The same treatment applies to the shared game menu and Quick Game build picker. Existing native close handlers and accessible names remain in use.

Manufacturing retains its existing Design/Blueprints tabs and Back to manufacturing action. Original UI controls and the circular wheel centre retain their existing design. Campaign setup text, narration, saved games, native game rules and renderer fallback are carried over from 0.99.111.

The shared native-control skin uses important background/shadow rules. The close-control styles use a scoped CSS layer with important declarations so that skin cannot restore the unwanted boxed face. Other controls retain their existing styling.

## Related fault found and fixed

The Quick Game close control was below its sibling content: the structures container had z-index 20 while the close button had z-index 2. Both screenshots and `elementsFromPoint()` established that the count/list covered the button and received its taps. The final Quick-only rule uses z-index 21. Final checks require the close button to be the actual hit target, then issue real physical taps and observe the picker closing.

## Verification and exact-build scope

See `work/panel-cleanup-112/VERIFICATION.json`, `installed-identity.json` and `checks.jsonl` for the final installed APK hash and focused checks. All runtime work used owned emulator5562 with its retained temporary userdata. The normal saved Campaign checkpoint was reused; no units or progression were seeded.

All nine shared Campaign panel states were exercised on the shared candidate: Build, Research, Intelligence, Help, Manufacturing, Unit Designer, Blueprints, Orders and Players. Physical close/reopen, the existing Designer/Blueprints return actions, wheel Menu/Back and compact Research/Help were checked. The shared game-menu chevron was also physically opened/closed in Maze.

The only change after that candidate was the Quick-only stacking correction above. The final installed APK was checked against the candidate: shared JavaScript is byte-identical, and the stylesheet differs only in that Quick close-button z-index. Focused final-APK checks cover the Quick picker at 2400 × 1080 and 1280 × 720, actual hit targets, physical close/reopen and restored wheel input, followed by a Campaign Research → wheel Menu → Help → game return journey. Earlier candidate checks are retained separately in `checks-shared-candidate.jsonl`; the pre-correction Quick visibility assertion is not used as a final pass.

No complete mission, long production suite or exhaustive mode-by-mode gameplay run was needed for this shared-header change. Source routing was checked for all supported Command Wheel entry points. APK entry comparison against 0.99.111 permits only the wheel script, stylesheet and new chevron icon among game assets, plus generated dexopt metadata.

## Reusable fixture lessons

- After viewport or mode changes, UIAutomator can expose a visible close control with zero native bounds. The previous helper tapped 0,0. Use the current DOM rectangle and iframe geometry, mapped to the physical viewport, and still send a real `adb input tap`. Do not confuse an automation coordinate failure with a broken close handler.
- Campaign archive Return goes to Home. Maze asks `Return to Maze Escort?` and returns to Maze setup; Back then reaches Home. Quick Game has its own corresponding return prompt. Inspect the actual screen before taking another Back action.
- Maze wheel mode can be reported while its native world is still opening. Wait for the visible Begin Escort briefing action, then enter normally before testing its controls. A temporary unresponsive observer during startup is not evidence of a menu defect.
- A DOM rectangle and enabled flag do not establish that a control is visible or tappable. Inspect the screenshot and the actual `elementFromPoint()` result. This caught the Quick picker stacking fault.
- Some early Quick startup screenshots preceded catalogue painting even though its DOM was populated. The accepted `quick-picker-held.png` and `quick-picker-held-compact.png` show the full catalogue, selected defence and chevron; both were visually inspected. The visible compact picker was then physically closed. Do not use the earlier pre-content captures as layout evidence.
- SwiftShader terrain compression findings remain in the existing terrain runbook. This task did not repeat that investigation or change other modes' renderer settings. Non-Campaign checks here establish menu/control behaviour, not restored terrain rendering.
- The unchanged Help research landing hero displayed a missing-image placeholder on this fixture; its catalogue icons rendered. Guide assets were not modified in this header cleanup.

The initial 0.99.111 source fallback, all earlier delivery APKs/source archives and original retained emulator data remain preserved. The final complete source package overlays these scoped edits and curated records onto the verified complete 0.99.111 source archive; private keys, credentials, raw userdata and compiled probe/APK artifacts are excluded from the new overlay.
