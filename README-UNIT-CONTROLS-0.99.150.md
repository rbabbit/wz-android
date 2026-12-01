# Unit controls — local test 0.99.150

- Heavy Gunner's bundled image is accessible in multiplayer. Grenadier and Mechanic use existing component artwork by ID.
- Manufacturing row **C** cancels that recipe's current units, waiting orders and repeats across your factories. **Cancel All** clears all your manufacturing. Neither removes completed units or construction/research orders.
- **All Tanks** selects armed ground vehicles, including wheels, tracks, half-tracks and hover. **All Borgs** selects combat cyborgs. Both are one-shot selections, release standing All Combat and retain normal movement controls. Trucks, support units and VTOLs are excluded.
- Compact Home Settings has a close X, interface choices, unit size and visible Play Games/Supporter Pack. No large Settings heading or Back button. In-game health/reload controls remain.
- Unit size defaults to **2x** when no size is saved. Existing explicit choices are preserved. Campaign retains original-size units/structures and original 5,000 zoom. Other modes retain their existing scaling/8,500 zoom and 2x combat defences.

Shared manufacturing/group controls apply where the mode provides those capabilities, including Campaign, FFA/Maps, Challenge, Duel, Towers/Survival and MP. Quick/Maze keep their distinct mode controls.

This is a signed local test APK with the existing data cache and controls. No GitHub, VPS, SourceForge or Play publication. Earlier APKs, complete source and saved states are retained. Audit, prepared private MP fixture evidence, exact-build checks and unverified limits are recorded under `work/unit-controls-150`.
