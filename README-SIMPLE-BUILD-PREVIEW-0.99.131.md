# Simple structure previews and stable Build menus — 0.99.131

Local small signed test APK, versionCode95000231. The user selected mock option3 and authorized these changes across games, explicitly requesting NO tests, then requested an APK. No emulator/gameplay/automated tests, uploads, feed changes or GitHub publication were performed. Compilation and signing completed; runtime behavior and performance improvement are unverified.

- Shared queued/placement previews now use minimal unfilled tower or building outlines instead of projecting every PIE vertex, sorting faces and filling triangles. Queue numbers are plain text below the site. Active placement/module footprints and valid/invalid colours remain. The original meshes are retained for module/facility/demolition hit geometry, not painted for queued building previews.
- Unchanged construction-site snapshots no longer invalidate the preview canvas. Status, coordinates, parent, foundation and catalogue changes still invalidate it; camera and terrain changes retain their existing redraw lifecycle.
- Build catalogue item separators and forced scroll snapping are removed. Row/art dimensions use whole CSS pixels and unchanged sizes are not rewritten. Selection backgrounds/outlines and swipe scrolling remain. Maze's separate defence-row separators are also removed.
- Each state reply refreshes the Build queue through updateHUD once; refreshLive(false) retains production/Orders updates without repeating the same Build refresh. Other callers retain the default Build refresh.
- Campaign, FFA/Maps/Challenge, Towers/Survival/Duel and Multiplayer use the shared command renderer wherever their mode exposes that Build menu. Quick/Maze retain their distinct native placement workflows; their Build-list row presentation is simplified through the shared wheel styling. No native construction rules, orders, queues, placement checks, selection permissions or game data were edited.

The small APK retains the existing direct signing certificate and immutable130 startup-data manifest. Install over130 to retain cached data/saves. The installed-file data download does not need to change for this UI-only update. The normal and Play build wrappers consume these same shared UI assets, but no Play AAB was requested or built for131.

Delivery/hash/signature metadata: `work/build-preview-131/DELIVERY.json`. Original files from before this edit are retained in `work/build-preview-131/before/`; the approved130 APK and complete source remain preserved. No claim of measured lag reduction or runtime validation is made.
