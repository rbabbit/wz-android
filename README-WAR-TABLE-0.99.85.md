# Warzone 2100 Android 0.99.85 — local war-table test candidate

This is the complete source for the normal direct-install APK, with the fifteen approved menu concepts retained in qa/war-table-09985/approved. It preserves the complete 0.99.84 source and native engines/data, including Maze Escort. Current effective source is at the archive root. Historical restoration profiles remain historical; do not apply them before building this version.

Build with JDK 17 or newer and Android SDK 36 using the bundled Gradle wrapper:

    gradlew.bat :app:assembleRelease -PplayStoreBuild=false

Set the existing normal signing key through the WZ_RELEASE_KEYSTORE, WZ_RELEASE_KEY_ALIAS, WZ_RELEASE_STORE_PASSWORD and WZ_RELEASE_KEY_PASSWORD environment variables. Private signing inputs are intentionally excluded. No AAB or publication is authorized.

This is a time-capped test candidate, not an assertion of pixel-perfect visual fidelity. Read design-qa.md and qa/war-table-09985/RUNTIME.json for observed checks and limits. The source includes real map previews/data rather than the mockups' invented tactical images. All game binaries and 2266 baseline assets retain their original content. The previously reported dark emulator terrain remains unresolved.

No VPS/update-feed/GitHub/Play publication occurred. Existing 0.99.84 APK/source remain the fallback. The owned emulator was upgraded without clearing the main app's data. One normal Towers saved match was created during checks.
