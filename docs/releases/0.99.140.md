# Warzone 2100 Android 0.99.140

Language-only release. The abandoned Vanilla UI experiment is not included; Original UI and Command Wheel remain available.

- Shared language support across Android menus, game launchers and custom interfaces for all game modes, including multiplayer, Guide and Hub.
- Reuses all 41 bundled Warzone translation catalogs and available Guide translations. Native translated unit/research names and player/chat/map content are preserved.
- Follows the selected game language, with Automatic/default handling and English fallback for unavailable translations. Some app-specific prose still uses English fallback; not every custom sentence is translated.
- French/German Home lettering and long-word fitting improvements are retained from the language test build.
- Native engines, gameplay, networking fixes, game data and maps are retained from the previous release.

Small direct APK: **289.47 MB** (289,467,457 bytes). First launch downloads approximately **665 MiB** of verified game data; cached data is reused and interrupted downloads can resume. The separate Google Play AAB includes install-time game-data delivery and live publisher ad configuration.

This release restores retained language-only 0.99.133 r6 source and increases its version to95000240 so it can replace the later local test versions. All game/UI APK assets match133 r6 by CRC/size (generated compiler optimization profiles excluded). Earlier bounded checks covered all41 catalogs/config mappings and French/German Home/Settings/Back; every language, game mode, gameplay journey and native-speaker accuracy were not exhaustively tested. No new gameplay tests were run for this publication.

APK SHA-256: `5a9a325d14ba139be2004ef8c02e2026c7cdb80a99fb8bb1a6ff0f19de8731ea`

[Small APK](https://sourceforge.net/projects/warzone2100-andriod/files/0.99.140/Warzone-2100-Android-0.99.140.apk/download) · [Complete matching source](https://sourceforge.net/projects/warzone2100-andriod/files/0.99.140/Warzone-2100-Android-0.99.140-Complete-Source.zip/download).

Previous releases and saved data are retained. The signed Google Play AAB is delivered separately for manual upload; no Play Console submission is performed.
