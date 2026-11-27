# Verification 0.99.98

Delivery candidate3, version0.99.98/code95000198. Installed APK SHA-256 `e1a5e09a243d50a8c301900e6fad87199a9e943444d69bca67b73f37c753e0a7` matched the artifact on disk. The established normal-channel signing certificate was verified with apksigner. New packaged JS/CSS and raster assets match current source bytes (delivery-payload.json). Release build/lint passed. Google demo ad flags retained. No AAB, publication, update feed or GitHub action.

## Reproduction and related fixes

Baseline0.99.97 showed Intelligence left=-386,width800: the old translateX(-50%) remained after moving left to14. Candidate1 corrected the origin, retained the transparent native-preview aperture, and supplied the small cover-style title and native-map bezel. A real selected report exposed dark text on the selected row; candidate2 fixed descendant contrast. Quick Game inspection then exposed the report covering the wave row; candidate3 reserves that row in Quick Game and Maze. No simulation/native runtime/map/reward data changed.

## Observed gameplay/UI evidence

- Candidate1: empty Intelligence list and all controls visible. Actual Mortar Pit research was assigned through the existing UI: queue add and native acknowledgement1, power2500→2482, then native completed report `R-Defense-MortarPit`, initialGrant=false/hasMessage=true, rotating model active with26frames and authored report/unlock text. No research completion or report was seeded. The old JS completedEvents counter remained0; native history and model are the completion evidence, not that counter.
- Candidate1: actual radar tap counter increased0→1; after native frame settlement, terrain-view matrix changed and the displayed viewport footprint moved to the lower map. The new frame passes input to existing controls. Immediate view reads were stale; settled evidence is recorded in radar-touch-1.json and radar-native-state-1.json.
- Candidate2: repeated real Mortar Pit research/report on the exact installed candidate. Native model active with18frames; selected row text readable. Header, frame, empty/selected report, search, keyboard return, panel close and wheel return exercised. Phone2400×1080/density320, compact1280×720/density320, tablet2048×1536/density240. Settled phone/tablet captures show native preview/description and all report bounds inside the viewport. Early resize/selection frames are retained but are not passed screenshots.
- Candidate2: Quick Game Level1 and native Heavy Machinegun Guard Tower defence report opened with actual model/description, then return confirmation. Maze mission1 briefing opened. This revealed the status-row overlap fixed in candidate3.
- Exact delivery candidate3: Maze mission1 briefing/Begin Escort; compact header, six-sector wheel and native Heavy Machinegun Guard Tower report; report top102CSSpx clears the convoy/wave row. Native description and model visible; close and Return→Maze→Home passed.
- Exact delivery candidate3: Quick Game Level1 native phase build; header and defence report/model/description; asserted report top is below the complete Quick Game status row. Close restored controls. final-maze-*.png/json and final-quick-*.png/json are exact delivery evidence. Candidate3 changes only the mode-specific panel top/height from candidate2; its standard-game header, map framing, report data and model route remain the same.

Only owned headless emulator5562 used, with the retained dedicated disk and cached map. No pre-existing saved game, APK or source archive was overwritten. Matches used native starting units and real research; the external observer read reports and projected real ADB touch targets. It was outside the delivery APK, then removed. No QA helper/seed/progression mutation was added to the product.

## Bounds and limits

The conservative wall-clock window began17:46:38UTC, including audit and implementation, with a hard stop18:16:38UTC. Testing and restoration finished18:15:40UTC, as recorded in restored.json. Build/archive packaging continued separately after emulator work ended. The original display is restored to1080×2400/density320/free rotation; app stopped and helper removed.

Original UI/default preference and shared Main/Multiplayer page-injection routing are retained; there were no Java changes in this task. An Original UI battle, live multiplayer, full Campaign/Towers/Survival/Challenge journeys and complete later missions were not rerun in this focused window. Existing engine-rendered blue console messages and the emulator's unusually dark terrain remain native behaviour; no claim is made to have replaced the native console notification route. The cancelled monochrome redesign was not implemented.

Two fixture issues were diagnosed separately: research controls live in the inner game document, while Intelligence lives in the outer host; and the observer could briefly be unavailable during a new native page load. The fixture now searches the correct document and waits for observable native readiness without restarting/reseeding the game. No product failure is inferred from those fixture errors.

Visual QA: design-qa.md, final result passed for the approved scope. Future limitations are explicitly recorded rather than claiming every game path was tested.
