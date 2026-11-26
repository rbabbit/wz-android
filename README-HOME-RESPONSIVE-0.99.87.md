# 0.99.87 — Responsive Home test only

Replaces .86's single contained Home image with independent native artwork
elements and a full-bleed background. Other destination screens and gameplay
remain unchanged. Existing .84/.85/.86 APKs, complete source and saves retained.
No publication, VPS update-feed change, GitHub upload or Google Play delivery.

## Rendering

- HomeModesView: native layout, scroll region, buttons and fixed utility footer.
- HomeLayout087: layout in dp, two-column modes/two-row footer on compact phones;
  three/two modes and single-row footer on wide phones/tablets. Project note is
  below the first viewport on compact devices and reachable by body scrolling.
- HomeArt087: individual original bitmap regions and edge masks from the exact
  approved Home artwork. Lettering, icons, logo, tabs and Project copy are retained.
  Native buttons remain accessible and provide touch/focus feedback. No new font
  or icon substitutions. Labels are artwork, not reflowable editable native text.
- Full-bleed cleaned background plus a separate metal footer rail. Native content
  respects cutouts/system insets. Scenery may crop at different aspect ratios.
- MainActivity already handles window/density changes without recreation; Home
  reads current density and forces its content geometry to remeasure accordingly.
- Minimum native touch size is 48dp. Checked 48dp on the compact phone, 56.5dp on
  the wide phone and 72dp on both emulated landscape tablet configurations.

## Exact APK evidence

The same signed bytes copied to the delivered APK were installed over the main
app on owned emulator-5562. No app data was cleared and no gameplay was launched.

- Wide phone: 2400x1080 @320dpi.
- Compact phone: 1280x720 @320dpi; all modes visible initially, two footer rows,
  Project story scroll and return, Maze Escort/Back and Settings checked.
- 4:3 tablet: 2048x1536 @240dpi; Towers/Back checked.
- 16:10 tablet: 2560x1600 @240dpi; Campaign/Back and updates dialog checked.
- All nine main Home destinations and Back checked on the restored wide profile.
- Exit and reopen checked; no crash-buffer entries since installation.
- Original 1080x2400 override, 320dpi and free/0 user rotation restored.

Initial tablet metric changes followed the headless sensor's portrait orientation
and produced system letterboxing. Those were fixture captures, not valid landscape
tablet results. Locking the virtual display to rotation 1 produced the recorded
full landscape viewports; rotation was restored afterward. No product orientation
policy was changed. Physical tablets and portrait layout remain unverified.

The recorded continuous emulator check window, including baseline reproduction,
was **614.00 seconds**. This exceeded the requested 600-second limit by 14 seconds
during the final reopen check. This timing failure is disclosed, not presented as
a passed budget check. No further emulator calls followed the final capture.

Build: JDK 17+, Android SDK 36, normal Gradle dependencies available:

    gradlew.bat :app:assembleRelease -PplayStoreBuild=false

The test uses the existing local Android debug signing certificate; no signing
key is included in source. Details, comparisons, original profile and checks are
under qa/home-responsive-09987/ and design-qa.md. RUNTIME.json includes APK hash,
profile matrix, test limits and the exact timing result. Source package includes
the complete prior source plus the effective Home changes and new QA records.
