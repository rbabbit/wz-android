# Quiet technical diagnostics and Heavy Gunner artwork — 0.99.132

Local signed small APK, versionCode 95000232. The user explicitly requested hiding technical errors, including launch failures, across game modes and correcting the normal Heavy Gunner picture, with NO tests. Compilation and signature packaging completed. No emulator, gameplay, automated tests or publication were performed; runtime behavior remains unverified.

- Native `Error! (Check your logs!)` console messages are suppressed in the shared, Towers, Multiplayer and separately retained Maze engines. `tools/quiet_engine_errors.py` changes the diagnostic format's first byte to NUL in each verified WASM data section. It does not relink or substitute engines, modify executable code, or change gameplay/networking. Native diagnostic logging remains. The normal and Play packaging wrappers apply this presentation patch after their existing networking preparation.
- Engine launch/runtime error panels and technical alert dialogs are log-only. Android engine failures retain their log and failure handling while hiding the displayed details. Multiplayer engine failure retains its error record and returns to the lobby. No failed engine is marked ready or resumed.
- This hides failures; it does not repair rejected map structures, raise structure limits or recover a failed launch. The reported Black map error's underlying condition remains.
- The light-body `CyborgCannon` recipe now uses the official Heavy Gunner unit image rather than the similarly named research illustration. Super Cyborg recipes and actual production are unchanged. Artwork provenance is beside the asset.

The 0.99.131 simplified build previews remain included. The small APK retains the previous direct signing identity and immutable 0.99.130 external-data manifest. No data download or feed was published or changed. Previous APKs, complete source archives, saves and prepared states remain preserved.

Delivery and SHA-256: `work/errors-art-132/DELIVERY.json`. Native format changes: `work/errors-art-132/native-presentation.json`. Complete matching source is retained in `C:/timerApp/releases/0.99.132-local/`.
