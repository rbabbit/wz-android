# Warzone 2100 Android 0.99.88 — All Screens test build

This is a local test delivery. Nothing was published to the VPS, update feed, GitHub or Google Play.

The accepted responsive 0.99.87 Home remains the starting screen. Campaign, Towers, Survival, Quick Game, Maze Escort, FFA, Challenge, Maps, Multiplayer, Guide, Hub, About, Rewards and Saves now share the approved war-table materials, printed reference headings, condensed headings, typewriter paragraphs, rectangular controls and dark footer. All controls retain real selection, progress, locks, downloads, networking, inventory and save actions. Settings, Play Games and the retained music setup keep their existing layouts with shared styling, as requested.

Native Android owns the menus and setup views. Guide and Hub retain their existing WebViews. The existing native/WASM game engines, gameplay HUDs and game data remain intact. All thirteen .wasm/.data assets match .87 byte for byte; see qa/all-screens-09988/asset-integrity-delivery.json. Live map previews show actual map layouts with a menu-only sepia treatment. They differ from the illustrative battlefield art in the mocks; live lobby, Hub and save data also differ from the sample mock content.

Dossier copy wraps in native scrollable columns. Smaller phones can scroll setup content while Back and the common footer remain visible. The layout uses actual usable bounds and cutout insets. The QA folder contains phone, compact phone, 4:3 tablet and 16:10 tablet iteration evidence, native reports and the test clock. A complete final-candidate tablet/all-screen repeat was not finished within the three-hour cap.

## Build

Use the included Gradle wrapper, Android SDK36 and the Android Studio JBR:

    ./gradlew.bat :app:assembleRelease --offline -PplayStoreBuild=false

The release output is unsigned unless publisher signing is configured externally. Signing keys are not included. The delivered APK uses the same local test certificate as prior test APKs, so it updates the existing lab package without clearing saved data.

## Test scope and limits

Tests use only the owned headless emulator5562. Real starting game states were used; no seeded units, wallet edits or imported save fixtures were used. A separate existing same-signer instrumentation helper read actual native reports without being bundled in the APK. Private Multiplayer used an isolated unlisted local desktop host; no public room was joined and no chat was sent.

Campaign video download/playback, Alpha start, Save and Continue restore were observed. Early Towers, Survival, FFA, Challenge, Quick Game, Maze Escort and downloaded Maps journeys were checked, together with menu/keyboard returns. The private room Ready action started an actual controlled match and returned through the lobby to Home. The last candidate adds native nested-scroll ownership after the earlier engine regression; exact-candidate UI and gameplay evidence are distinguished in RUNTIME.json. Hub replay navigation/error/Back states were observed, but playback could not be verified with the available public fixtures.

Full matches, all map variants, the complete fifteen Maze missions, account sign-in, billing/ad delivery and external purchases are outside the observed test scope. The previously reported unusually dark emulator terrain remains; its cause is unverified and no gameplay rendering fix is claimed. Existing saved states and prior APK/source releases were preserved. Test-created saves are identified in the QA record.

The complete source archive preserves the full .87 project and overlays every effective .88 Java/resource/Guide/Hub/font/legal change, plus the relevant evidence. Its manifest and ZIP verification cover the effective overlay and unchanged base records. The test helper APK, signing keys, build caches and candidate APKs are excluded.
