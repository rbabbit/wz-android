# Home footer and Settings audit/delivery

2026-11-28. Local0.99.121, version code95000221. User authorized only the stated footer/Settings changes and explicitly required preservation of the important Home page, Quick Game and Maze, leaving a future sixth tab for later. The generated mock's rearranged game modes are excluded by that instruction.

## Before editing

Installed0.99.120 was captured in owned emulator-5562: `before-home.png`, `before-settings.png`, `before-ui-settings.png` in `work/home-settings-121`. Home contained seven footer actions including Exit and separate In-game UI. Settings contained Music on, Play Games and conditional Supporter Pack; UI choices were in a separate dialog. Source confirmed Music defaults true and Command Wheel is the unset UI preference. Existing choices must not be reset.

## Implementation boundary

HomeModesView removes only Exit and standalone In-game UI. Five original raster footer buttons are distributed across one row where width permits; narrow widths retain two rows and48dp targets. HomeLayout087 keeps the original footer allowance when computing body geometry, preserving all eleven original body boxes and the responsive mode placement. The scenery, sprites, game-mode callbacks and native gameplay are unchanged. There is no new sixth tab or speculative mode.

HomeSettingsDialog uses the retained parchment/font styling and native Music switch, section heading and radio choices. Music writes the original MainActivity preference and runtime boolean. Both UI entry points share InGameUiSettings.setCommandWheel and retain the same preference key. Play Games and conditional Supporter Pack callbacks remain. Changes save as selected; Android Back and dialog Back close normally. The dialog content scrolls if a smaller available height requires it.

## Exact build and checks

Retained signing identity verified, release compilation successful. Installed APK hash matches `final121.apk` and the packaged delivery. All2451 APK assets compare identically with0.99.120, covering engine binaries, maps, media, Home artwork and WebView game controls. Only six Java/build source files are overlaid; task-only patches and original source fallback are retained.

Sixteen checks passed on the exact APK. Wide Home mode targets match their before-screen bounds. Independent old/new layout comparison verifies all eleven body boxes at seven viewport sizes, with footer targets at least48dp. Actual wide2400×1080 and phone1280×720 screenshots were inspected. Home game arrangement/artwork is retained, the five footer controls fit, and Settings choices/Back are visible without clipping. Before and delivery Home were reviewed together; the mock is used only for Settings grouping, never to relocate game modes.

Physical taps verified Music toggling and Original UI persistence after restart, then Command Wheel persistence and original Music restoration. Repeated Android Back/reopen retained explicit choices. Baseline Music and UI were both on/Command Wheel and were restored. Actual Quick Game's Greenhaven level grid and Maze's Cliff Maze mission page opened and returned. About, Guide, Hub and update dialog footer targets opened and returned; no update was accepted, account sign-in initiated or purchase made. The captured updater reports installed0.99.121 and latest available version.

One test lookup initially failed because it expected mixed-case dialog actions while Android exposed uppercase. The screenshot showed both actions present; the case-insensitive fixture was corrected, and remaining checks passed on the same APK. It was a fixture error, not a product defect. Its log is retained separately.

## Ceiling, restoration and limits

Budget start09:11:21UTC; test setup, build, install and checks stopped09:25:08UTC, before09:31:21UTC ceiling. App force-stopped. Existing app data retained with uninstall-k during the large APK install; the owned emulator's temporary storage reservation settings were restored exactly. No prepared saves, progression or currency were cleared/seeded. Other emulator sessions and physical phone were untouched. The viewport returned to2400×1080.

No complete mission, in-game Music playback/download, real network account/purchase, full mode/gameplay regression or physical-phone check was performed. Music default-on is established by the unchanged true fallback and retained actual enabled state, not by clearing user data. Previous0.99.120 artifacts are preserved. This is a local test delivery; new APK/feed/GitHub/SourceForge publication requires the user's separate approval of this exact build.
