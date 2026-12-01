# Unit visual size — local test

Real app package `com.rbabbit.warzonetowers.lab`, version code 95000254.
Install as an update. Settings > Unit visual size offers 1x–5x; the first-test default is 3x. Changes apply when a game is next opened. Existing starting units, newly produced units and enemies use the same local render scale. Factories and other structures keep their original size.

The native model transform scales bodies, propulsion, cyborg animation, turrets and attached muzzle flashes together. Screen selection radius follows the enlarged display. Small health bars have a fixed 36-pixel logical width and show for selected/damaged units through the native visibility/status paths. Shield indicators remain supported. Native unit stats, collision radii, movement, costs, production and synchronized multiplayer state are unchanged.

Shared Campaign/FFA/Maps/Challenge/Duel, Towers/Quick/Survival, multiplayer and Maze engines are included. Retained link recipes preserve steering, multiplayer TCP/IPv6/lobby fixes and frozen package tables. Maze's retained 400-tile/convoy baseline was rebuilt byte-for-byte before replacing its rendering objects. This is separate from Heavy Works; experimental factories/maps/components are not imported.

Runtime evidence and limits are in `work/unit-visuals-145/VERIFICATION.json`. This is a local phone-test delivery, not an all-mode gameplay certification. No commits, releases, VPS/feed, SourceForge or Play changes are authorized or performed. The next published version must use a version code above 95000254 so it can update this test installation.

Native rebuilds use the retained WSL warm caches and original native build dependencies, as do the existing project native recipes. Generated changed sources and exact isolated link commands are retained under `vendor/native-unit-visuals-145`.
