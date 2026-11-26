# Warzone 2100 Android 0.99.89 — Menu fixes test build

Local test APK and matching complete source only. Nothing is published to a server, update feed, GitHub or Google Play. Existing .88/earlier APKs, source archives, saved games and prepared states are preserved.

## Changes

Subpages use the safe viewport for their actual content. The repeated Warzone branding, page-title plate, decorative header photographs, large Back control and Guide/Hub/About/Check for updates footer have been removed, together with their reserved layout height. Those four destinations remain on the accepted Home. Structural controls scale to the visible slot extent at small heights instead of retaining a minimum body height that pushed Play below the screen. No replacement header Back button was added. Android system Back retains the existing navigation paths.

Maps keeps its Saves and Refresh actions in the body, with search/filter controls below them. The last candidate corrects their drawing order so the paper panel cannot cover Refresh. Long lists and native/WebView reading content remain scrollable. The Guide research image now uses its natural responsive aspect ratio without a height cap that left unused width. Empty Saved Games lists collapse the unused detail panel and use the full paper width.

Rewards category changes now choose a valid visible item before looking up its preview; an empty eligible category clears the preview safely. This fixes the reproduced Defences crash (Unknown reward item after the selected ID was cleared), and covers the same path in all four categories. Inventory, prices and purchase policy are unchanged.

App updates uses an explicit light dialog theme, paper background and dark readable text/buttons. Checking, Check again, Close and reopen retain the existing updater logic. No update feed or installer security policy was changed.

The accepted Home source/art is unchanged; its phone capture is pixel-identical to .88. Bundled native/WASM engine, game-data, Escort and Home asset records are unchanged from .88. Menu Java remains native Android; Guide/Hub keep their existing WebViews.

## Build and verification

Build with Android Studio JBR, SDK 36 and the included wrapper:

    ./gradlew.bat :app:assembleRelease --offline -PplayStoreBuild=false

Signing inputs remain external. The test APK uses the same existing local test certificate as .88.

Focused testing uses only owned headless emulator 5562. The user initially capped testing at 15 minutes, then approved 5 and 10 extra minutes after emulator display-change failures, for a maximum of 30 minutes of timed testing. Stage timings, exact candidate hashes, screenshots, observed paths and fixture corrections are recorded in qa/menu-fixes-09989. See RUNTIME.json for the completed scope and remaining limits. No seeded units, wallet edits, purchases, save deletion, imported saves, public room joins or external messages were used.

The normal emulator update was rejected for insufficient storage. Android's same-signer keep-data reinstall retained appId 10229; the existing Towers saves were observed afterward. Display sizing is checked against the actual screenshot dimensions and fresh UI bounds before responsive taps. Original emulator display settings are restored afterward.

The original host GPU renderer produced input-focus ANRs during repeated display overrides. Android traces showed renderer/WebView display callbacks; the full cause is not established and no app source fix for that platform behaviour is claimed. Testing stopped on that fixture. The owned emulator was shut down without snapshot load/save, its userdata and encryption files were backed up offline, and the same AVD/data were cold-booted with SwiftShader. Tablet, compact phone and normal phone layouts and the real Maze briefing/2x/return journey then passed on the unchanged APK. The diagnostic software-renderer launch flag is confined to the owned emulator; it does not force software rendering on the delivered app. Persistent AVD configuration is unchanged.

The pre-existing unusually dark emulator terrain remains visible during the Maze gameplay check. Its cause is unverified and no gameplay rendering fix is claimed. Full matches, all map variants, completion of the 15 Maze missions, billing/account sign-in and replay playback are outside these focused menu/crash/dialog checks.

The complete source ZIP preserves the complete .88 source and overlays the effective .89 source and evidence. MENU-FIXES-09989-SOURCE-MANIFEST.json describes the current overlay; older source manifests describe their historical releases. Source manifest verification and full ZIP CRC verification are performed when packaging. Signing keys, app data, build caches and candidate APKs are excluded.
