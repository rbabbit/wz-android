# Compact Warzone 2100 Android website

This is the editable compact website shell published at https://wz2100.uk/ on 6 December 2026. Home/header now say **View download options**, Home explains **Opens the download page**, and the file action says **Direct APK download**, with file type and release size. The 14px layout, real game images, Back navigation, paginated catalogues and activity views are preserved. No videos or multiplayer screenshots are used.

The complete self-contained static site (16,174 files, including all real artwork, attribution, catalogues and generated map/equipment pages) is preserved in the separate [website-2026-12-06 release](https://github.com/rbabbit/wz-android/releases/tag/website-2026-12-06). `release.json` pins its ZIP SHA-256, file manifest and public-tree digest. This small Git directory exposes the exact editable JS/CSS/root shell; the ZIP contains every corresponding source file and runtime dependency. Extract the ZIP into a fresh directory for the full website. Its archive paths are relative to the public web root. The file manifest can verify every extracted file.

Activity uses the existing same-origin read-only `/api/players`, `/players/battles.json`, and `/players/battle.json` routes. Backend source is retained under `tools/vps`; authenticated `/stats` stays private. A plain static preview serves catalogues and detail pages; live activity requires those public API routes. Do not copy private databases or seeded test reports into this directory.

The direct APK/update feed and public Android release remain 0.99.203. The tested 0.99.205 production app and telemetry source are separately pinned at commit 92cbe633b1aedb7b305de3b32a2a455aab14ceff; its APK release is still a draft. This website release contains no APK and changes no Android release.

Owner direction for later: use only Google Play and GitHub source-code links. No download mirrors or releases were hidden/deleted in this website update.
