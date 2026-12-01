# Fixed 2x combat defences — local test

Real app package, version code 95000257. Native `REF_DEFENSE` structures render at a fixed 2x scale independently of the saved unit-size setting. This covers hardpoints, bunkers, combat towers, artillery and anti-air emplacements using that native type. The same model transform scales their bodies, turrets, barrel attachment points, animations and muzzle flashes, including native construction blueprints.

Factories (vehicle/cyborg/VTOL), research facilities, power generators and all other non-defence types retain their original structure rendering. Walls and gates remain unchanged so their segments still join. Native footprints, collision, range, damage, prices, construction times and game state are untouched. All players and all four existing engine families receive the same visual rule.

Retains the prior 8,500 manual/pinch zoom change, adaptive terrain fade/culling and picking grid, unit-size preference, health/reload behavior, touch controls, multiplayer networking and Maze convoy engine. The compact Settings design remains an approved mockup; it is not implemented by this defence-only change.

Exact APK checks and limitations are in `work/defence-scale-148/VERIFICATION.json`. Local test delivery only; no GitHub/VPS/SourceForge/Play changes. Previous artifacts, game data and saves remain preserved.
