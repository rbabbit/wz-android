# Build grid audit — 0.99.153

Baseline: installed 0.99.152 r7 on owned emulator-5562, 2400×1080. No user emulator or save data reset.

Maze reproduced live: escort-ready mission 1, tier 1, buildLimit 2, four convoy units. Picker 370×340 CSS pixels; one-column 66px rows and 54×46px research images. Screenshot maze-before.png. Source uses separate world-build.js with per-structure stock, native tier/tierWaves and mission-permanent locks. Intelligence uses native R-QuickIntel topics.

Shared source: catalogue currently one column; previews use tiny guide GIFs. ALL duplicates the three categories. Duplicate power/truck header takes space. Existing catalogue nodes already survive normal state replies; preserve this optimization. Fit currently remeasures all labels and redistributes rows. Scroll thumb updates synchronously per scroll event.

Implementation/check list:
- Two columns, two full visible rows sized from available viewport; large native model previews, readable names and actual cost/stock.
- Remove shared ALL and duplicate power/truck strip. Preserve categories, close chevron, guidance and current construction.
- Stable row geometry while scrolling; RAF-coalesced thin visible overflow indicator.
- Separate Maze/Quick tiered adapters: preserve native selection, locks, stock, Intelligence, placement and convoy actions. Never apply Quick wave thresholds to Maze.
- Verify distinct shared/Quick/Maze paths, small viewport and direct close/reopen; scroll must not issue native orders. Verify exact signed delivery APK, retain complete matching source. No publication.
