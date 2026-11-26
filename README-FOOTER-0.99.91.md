# 0.99.91 — compact Back and Strategy by Design footer

Local signed test build, not a publication.

The approved compact dark-metal `‹ BACK` button sits at the left of the existing subpage rail. `STRATEGY BY DESIGN` stays centred on that rail. The visible rail remains28dp high; the button face is22dp high with an expanded touch target in the existing empty gutter. The content layout, existing artwork and Home navigation footer are unchanged. A before/after Campaign capture showed identical pixels above the rail.

Every `WarTableScene` uses this shared footer. It invokes the page's existing Back callback, preserving nested reader, mission, saves and mode navigation. Home retains its existing actions; Settings/update dialogs and gameplay HUD retain their current controls. There is no scrolling tagline or enlarged footer.

See `qa/footer-09991/audit.md`, the actual PNG/XML captures, check result JSON files and verification note for observed scope and limits. Tests use only the owned headless emulator5562 and retain existing app data/saves. No purchases, account changes, public-room joins, saved-game deletion or prepared/seeded game fixtures are used. Gameplay/native engines are unchanged and are not rerun for this footer-only change.

The normal non-debuggable release build uses the existing local test certificate and versionCode95000191. Complete source preserves the full0.99.90 source archive with the changed scene, version and QA/documentation overlaid and verified. Private signing inputs and emulator data are excluded.

Fallback APK: `C:/Users/punke/Downloads/Warzone-2100-Android-0.99.90-Responsive-Menus-Test.apk`.

Fallback complete source: `C:/timerApp/releases/Warzone-2100-Android-0.99.90-Responsive-Menus-Source.zip`.

No VPS/feed, GitHub or Google Play publication is authorized or performed.
