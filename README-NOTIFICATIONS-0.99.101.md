# Warzone2100 Android0.99.101 — source-led notification audit

Inventoried bundled notification routes and corrected shared styling gaps: native popup action text, command toasts, inline feedback and descendant/button/focus colours. Existing Android notices are guarded against page-skin recolouring. Gameplay/event handlers, saved states, menu artwork and the optional Command Wheel remain intact.

See qa/notifications-source-101/AUDIT.md and inventory.json. Verification covers source, native compile/link integration,1,512 computed-style component checks and the signed APK payload. It does not claim live execution of each notification. No emulator was used in this pass. The prior multiplayer rendering issue remains outside this change.

Local demo-ad APK and complete corresponding source only. No publication, AAB, GitHub or update-feed change.
