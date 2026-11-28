# Maze Escort design audit and mocks — 2026-11-28

Scope: user-supplied three Maze Escort screenshots, source inspection and three independent preview mocks. No implementation, build, emulator launch or publication. User is gathering additional issues; Crystal Skirmish ownership audit remains separate and unfixed.

Screenshot observations: duplicate top logo/menu and second gameplay toolbar; Back/Menu/Build/camera/convoy actions duplicate wheel controls; tall Build picker has competing selected/new-tier highlights and weak locked-tier hierarchy; Menu opens an unwanted upper-right panel. These screenshots are the supplied current evidence, not a new live test.

Source confirms command-wheel.js inPlaceMenu excludes maze (line 59), so maze Menu falls through to #cw-menu panel rather than same-position wheel behavior. CSS still retains #world-header below the wheel header in a 90px two-row layout. Maze's own world-build.js exposes build, camera-follow toggle, convoy pace, Intelligence, Start escort and Menu behavior. Preserve this distinct game; do not give it Campaign Research/Manufacture/Units/combat actions or invent Power, Save, Rewards or minimap controls.

Tier behavior is native Maze snapshot.escort.tier/tierWaves/build limits: availability, first-seen tier indication, exhausted stock and mission-specific permanently locked tiers must be retained. Do not assume Quick Game's wave thresholds. world-build.js lines 538 onward distinguish selected tier, available tiers, new tier, and unlock text; some tiers stay locked for the mission.

Mock constraints: retain logo and one compact status header with mission/convoy/wave/route/lead health; remove redundant top action buttons and duplicate toolbar. Keep wheel launch location and mode-specific handlers. Menu should open at the wheel location with only supported actions, including its Return flow, rather than an upper-right popup. Three independent designs show distinct horizontal tabs, vertical tier rail and lower defence dock. T1 selected, T2 available/new, T3/T4 visibly locked; original defence names/stock retained. All three shown once inline, in generated result order. The mocks show Build open and wheel closed; they do not visually certify an implemented menu or live interactions.

See displayed-mocks.json for exact selection mapping. Outputs are preview-only at the image generator's retained default location. Await user selection/refinements before code or a new build. Do not treat previous 0.99.119 publication approval as approval to publish a future fix.
