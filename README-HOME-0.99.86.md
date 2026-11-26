# 0.99.86 Home-only visual test

This test changes only Home and its Settings/Exit wiring relative to 0.99.85.
The approved 1672 x 941 Home PNG is drawn by a native ImageView, with thirteen
accessible native Buttons positioned using the same uniform transform. The
lettering, icons, tabs, footer, photographs and Project note are part of that
supplied artwork. This is an artwork-based menu, not individually recreated
editable text/plates, HTML or CSS. No new image generation was used.

Artwork is fully contained in the safe landscape viewport. Wide screens retain
black margins; display cutouts can make those margins asymmetric. Text scales
with the whole illustration, rather than independently with Android font size.
Translations or different Home content will require artwork changes.

Existing destinations retain the prior implementation. Settings opens a native
dialog with the existing music preference and Play Games entry. The supporter
entry is retained for monetisation builds. Exit closes MainActivity.

The exact signed delivery APK was installed over the existing main app on the
owned emulator-5562. The initial reproduction and delivery check window totalled
550.24 seconds, below the requested ten-minute limit. No games were launched,
no saved states were seeded/deleted and the original 1080x2400 display override
was restored after checking 1080x1920. Other emulator sessions were not used.

Verified: all nine Home destinations and Back; Single Player stays on Home;
Settings and Play Games return; Check for updates; Exit/reopen; both landscape
sizes; native keyboard focus after traversing existing parent containers; no
crash-buffer entries since delivery installation. Music toggling/playback,
gameplay, downloads and purchases were not tested in this Home-only check.

Fixture notes: Android renders the Settings action as uppercase PLAY GAMES;
the initial test expected mixed case. A one-Tab focus assertion also assumed
there were no existing parent/background focus targets. These fixture assumptions
were diagnosed from screenshots/XML; the product was not rebuilt to satisfy them.
The final focused native button is recorded in checks.json and its screenshot.

Build with JDK 17+ and Android SDK 36 available:

    gradlew.bat :app:assembleRelease --offline -PplayStoreBuild=false

The delivered test uses the same local Android debug signing certificate as
0.99.85. No signing key is included. See design-qa.md and qa/home-faithful-09986/
for source reference, actual emulator captures, comparisons and test evidence.
Previous 0.99.84/0.99.85 APKs and source archives remain preserved. No publication.
