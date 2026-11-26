# Warzone 2100 Android 0.99.90 — responsive menus test build

Local test delivery only. No VPS update-feed change, upload, GitHub publication or Play release is authorized or performed.

## Change

Replaces the subpage coordinate-scaling skin with measured native layouts. Text wraps naturally, most page actions use 48dp targets, and primary launch controls remain outside scrolling descriptions. Columns change proportions on compact landscape phones and stack at narrow widths. Tablet content has a bounded width and height rather than enlarged controls.

The approved paper/metal materials, Home composition and real game callbacks are retained. Desk edge bands preserve the lower metal rail, with a separate content gutter. Guide, Hub, About and update navigation remain on Home; no shared header branding, oversized page title or header Back control is added to subpages. Android Back remains available.

Affected page families: Towers, Survival, FFA, Challenge, Maps, Campaign, Quick Game, Maze Escort and its mission list, Rewards, Saves, Guide, Hub, About/legal readers, Multiplayer lobby and optional Play Games. Settings keeps its current dialog layout with shared materials and a dark check mark. Music setup source/layout is unchanged; that class has no active MainActivity entry point in this checkout.

Guide's research introduction reflows beside its text. Hub's search and tabs share a wrapping toolbar. Multiplayer avoids applying its Activity's cutout inset twice. List labels retain their heading fonts after refreshes. Campaign hides the covered Home content from normal accessibility traversal while open. Play Games uses the shared button materials, including its disabled Connect action.

Native engine/WASM/data binaries and all compiled artwork resources are unchanged from 0.99.89. The earlier Defences safe-selection and readable update-dialog fixes are retained.

## Evidence and limits

Audit before edits: `qa/responsive-layout-09990/audit.md`, 27 actual emulator captures, plus a pre-change source fallback retained locally. Subsequent PNG/XML captures and check results are in that QA directory. Read the delivery verification note there for observed checks and fixture limitations.

Profiles use the owned headless emulator-5562 with its retained data and software renderer. They represent dense/wide phone, compact phone and 4:3 tablet viewports; they are not physical-device tests. Existing saves are preserved. No account sign-in, cloud backup/restore, billing purchase, public multiplayer join or full-match certification is implied. The previously observed dark emulator terrain remains outside this layout repair.

The complete source archive carries a SHA256 overlay manifest and preserves unchanged entries from the complete 0.99.89 source archive. It includes application source, bundled resources and native assets needed by this project, without private signing keys or emulator userdata. The test APK uses the existing local test certificate and is a normal non-debuggable release build.

Build with the project's Android SDK/JDK and the existing signing environment using `gradlew.bat :app:assembleRelease --offline -PplayStoreBuild=false`. The signing environment is deliberately not included in the source archive.

Fallbacks remain at `C:/Users/punke/Downloads/Warzone-2100-Android-0.99.89-Menu-Fixes-Test.apk` and `C:/timerApp/releases/Warzone-2100-Android-0.99.89-Menu-Fixes-Source.zip`.
