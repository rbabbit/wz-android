# Warzone 2100 Android 0.99.104 — menu cleanup

Local normal-channel APK for the user to test. Demo rewarded ads remain enabled.

Implemented the approved FFA/Maps/Challenge layout cleanup and the same pattern on Campaign, Quick Game, Towers, Survival and Maze. Primary launch/ad actions are compact at the footer right; Back remains at footer left, with Strategy by Design centered when space permits. Campaign keeps both Continue and New Campaign in the footer; video download remains accessible in the header. Maze Select Mission remains accessible in the header.

FFA removes the Originals/2/3/4-player control strip and ORIGINAL MAPS title; all maps remain accessible through one flat browsing sequence. Its preview uses the available panel, with small map-name/body text and difficulty in the header right. Challenge uses a small name and header-right difficulty. Maps removes its duplicate right title and FFA header selector, enlarges the preview and retains FFA/Teams through a compact body option. Towers difficulty and Survival map choices move to the header left. Quick Game level choices move into a horizontally scrollable header left. Existing callback objects are reparented rather than replacing their behaviour.

Oswald is used for native menu/body text, system-themed app controls, app-drawn labels and the shared menu web skin. Existing artwork and brand logo images are retained. Displayed Wins, best-time/no-time/longest-survival fields and ad retry/unlock explanatory filler are removed. Underlying records, completion progress and rewarded-ad eligibility rules are retained; empty No wave record placeholders are hidden.

BUILD ONLY: the user explicitly requested NO testing and will check the APK. Test/lint tasks, emulator/device use, screenshot capture and runtime verification were not performed. Compilation is not evidence of correct runtime layout or gameplay. No claim that this APK was tested or visually verified. Previous releases and saved/prepared states remain preserved.

No AAB, publication, update-feed change, GitHub commit or upload is part of this delivery.

Complete source preserves the prior 0.99.103 source archive and overlays the exact current Java/resources/assets/build files. No private keys, credentials or app data are included. Rebuild using the normal Gradle release task with external signing inputs and warzoneMonetisationTest=true; test/lint tasks were excluded for this user-requested build.
