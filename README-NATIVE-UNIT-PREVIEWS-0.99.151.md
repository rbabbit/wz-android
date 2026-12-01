# Native unit previews — local test0.99.151

Complete-unit previews now use Warzone's native template renderer rather than research icons or handwritten cyborg mappings. Body, propulsion, every turret, native special-unit identity and player colour come from the current engine's component stats. This applies to Manufacturing, Blueprints, production Orders/current/waiting rows and the Original designer summary and small field production-status panel. Compact designer choices remain individually labelled components.

Unknown components show Preview unavailable. Preview generation does not unlock research, register designs, create units or alter multiplayer rules. It runs locally from a per-game request/cache.

Retained150 controls: row C and Cancel All, All Tanks/All Borgs selection, compact Settings, unsaved2x default; original-size Campaign remains separate. Other modes retain prior size preferences/defence scale/zoom and health/reload behavior.

Native builds use tools/build-unit-previews-151.py in the retained WSL caches, then tools/integrate-unit-previews-151.py. All five150 link recipes are preserved except the component/hci objects implementing previews. The actual native header and generated source/link manifests are under vendor/native-unit-previews-151. Build the small update with tools/build-unit-previews-apk-151.py. Game data manifest/payloads are unchanged.

See work/unit-previews-151/AUDIT.md and VERIFICATION.json for observed checks and limits. Local APK/source only. No GitHub/VPS/SourceForge/Play publication.

Final candidate is r3. It also moves Original UI Tanks/Borgs selectors above the bottom dock, avoiding the reproduced Patrol/Music overlap. They hide while the field status panel is open. Native assets and main Manufacturing/Blueprint/Orders renderer are identical across151 signedr1–r3.
