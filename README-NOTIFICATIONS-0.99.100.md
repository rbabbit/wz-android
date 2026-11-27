# Warzone2100 Android0.99.100 — notification follow-up

Local demo-ad test APK. Four reproduced display faults and one source-reviewed palette exception were corrected: mode-status placement, native multiplayer status contrast, reward receipts, defeat transition caption and Duel replay palette (last path source-reviewed only). Keep the approved game HUD and menu artwork.

This build is partially verified. Multiplayer room/game rendering remains black in the owned emulator, blocking native popup checks. Native notification cards, Campaign objective/outcome events and several rare failure/end-state cases remain unverified. See qa/notifications-live-100/VERIFICATION.md for the exact evidence and remaining gaps. Do not publish this build as an all-notifications pass.

Build with tools/build-normal-apk.py and --test-ads, an appropriate locally supplied signing key, Android SDK and JBR. Private signing inputs, test saves/preferences and private server data are excluded.
