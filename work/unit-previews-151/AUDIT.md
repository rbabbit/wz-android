# Native unit previews151

Reported defect reproduced in150 source and user screenshots: complete designs were represented by one equipment research icon. Heavy Gunner was a special static-image exception. Body, propulsion, turret mounts, variants and team colour were absent.

Checks: native template resolution; complete body/propulsion/equipment; light/heavy cyborgs and support roles; commanders and transports; saved designs with unavailable research; missing mod components; Manufacturing, Blueprint library, Orders/current/waiting and Original designer summary; mode-specific engine lineage; framebuffer restoration; session/player cache; menu returns and retained selection/cancellation. Compact designer remains a component chooser; its buttons describe individual components, not whole units.

Implementation uses displayComponentButtonTemplate, the same native function as Warzone template buttons. It renders a local DROID_TEMPLATE in a private framebuffer. No research availability, queue, unit count or synchronized game rule is changed by a preview. Requests contain component IDs, not translated names. Current native stats resolve them. Default AutoRepair is excluded from visible equipment; brain identity takes precedence over its built-in weapon. Missing IDs fail explicitly instead of substituting unrelated art.

All five linked variants retain150 link recipes, replacing only component/hci objects. Campaign keeps original unscaled component source and separate stock wasm alias. Existing 2x unsaved default, user size preference, defence scale, health/reload and controls are retained.

205 diagnostic MP requests:196 actual native renders,8 requests containing catalogue-only mod components absent from this engine,1 deliberate missing-ID rejection. Every available request matched native component IDs. All22 native prefab templates rendered.14 available bodies across6 propulsion variants,79 available weapon entries, all bundled support entries and Dragon double-turret rendered. This is renderer coverage, not certification that every arbitrary combination is legal to manufacture. Before/after native template/factory snapshots were equal.

The matrix used initial151 raster scale; final151 increases raster resolution and rejects a still-clipped preview. Current diagnostic151 repeats visible MP cyborgs, fresh Cobra/HalfTrack/Flamer design saving and actual manufacturing with final assets. No seeded units/research used.

Additional consumer audit found TowersStatus reading recipeThumbnail only from the cache. Finalr2 gives active production rows their own native preview element so a new unit requests its exact image without first visiting Manufacturing. The research and idle factory paths retain their existing behavior. No native assets or main command-page logic changed between signedr1 andr2.

Original UI visible regression:150 anchored Tanks/Borgs after the top-row Repair control, covering Patrol/Music.151r3 uses bottom-left space above the dock and hides the selectors while TowersStatus is open. Command Wheel placement stays within its existing flags row.
