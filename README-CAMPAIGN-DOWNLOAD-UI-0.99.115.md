# Campaign download UI and Command Wheel default — local test 0.99.115

Command Wheel is the default when no UI choice is saved. Explicit Original UI selections remain respected. Campaign video download progress now appears in the top toolbar alongside “Please Download Video first to Play”; the header is removed after the movies are verified and installed. The existing downloader, media hash/inventory checks, narration, Project copy and native engines are retained.

See `docs/qa/CAMPAIGN-DOWNLOAD-UI-0.99.115-2026-11-27.md` for cause, implementation and fixture workflow. Curated evidence and `VERIFICATION.json` are in `work/campaign-download-115/`; frozen `DELIVERY.json` records APK and full-source hashes. The source archive preserves the complete 0.99.114 source and overlays this repair and evidence. External helper code is QA only, excluded from the normal demo-ad APK. No private signing inputs, compiled helper APK or raw userdata were added.

Normal local test APK and complete source only. GitHub updates are documentation only; no app/APK/feed/Play publication. Stop focused checks when complete, before the one-hour ceiling of 19:49:42 UTC.
