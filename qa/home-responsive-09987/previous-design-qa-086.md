# Home-only design QA — 0.99.86

Scope: the selected Home screen, its native touch targets and navigation returns.
This result does not approve the other screens or overall app design.

Source visual truth: `C:/Users/punke/Documents/ChatGPT Image 25 Nov 2026, 13_35_58.png`.
Retained source: `qa/home-faithful-09986/approved-home.png`, 1672 x 941 pixels.
Implementation: `qa/home-faithful-09986/delivery-home-restored.png`, actual signed
delivery APK on emulator-5562, 2400 x 1080 physical screen pixels, density 2.
State: Home / Single Player selected; no dialog or keyboard focus highlight.
Native Android UI, not a browser; CSS size/deviceScaleFactor are not applicable.

## Comparison evidence

- Full view, source and emulator together: `qa/home-faithful-09986/comparison-home-full.png`.
- Focused tabs, modes, footer and Project note together: `qa/home-faithful-09986/comparison-home-details.png`.
- Whole device view including margins: `qa/home-faithful-09986/delivery-home-wide.png`.
- Second viewport: `qa/home-faithful-09986/delivery-home-16x9.png`, 1920 x 1080 pixels.
- Geometry: `qa/home-faithful-09986/comparison-geometry.json`. Wide capture artwork
  bounds are (306, 0)–(2225, 1080). This region was isolated and normalized to
  1672 x 941 for comparison. Black margins and the device display-cutout safe
  area are excluded only from the normalized comparison, visible in full captures.

## Findings and iteration history

Before editing, reproduced the prior Home on the owned emulator; evidence:
`qa/home-faithful-09986/before-home.png` and XML. P1 mismatches were the wide
cut-out display font, substituted icons, generic plaques instead of hinged tabs,
wrong footer material, approximate composition and replaced Project note.
The issue/check list was recorded before edits in `issue-checklist.md`.

Fix: use the exact supplied raster artwork and a native accessible touch layer
with one common aspect-preserving transform. No regenerated logo, substituted
icons, new typeface or separately scaled backdrop. This is deliberately an
artwork-based menu; it is not a claim to have recreated editable component art.

Post-fix full-view and detail comparisons were opened together and inspected.
All five fidelity surfaces were checked:

- Typography: original condensed headings, mixed-case utility labels, line breaks
  and typewriter story text retained inside the exact source artwork. No second
  set of visible native letters or replacement font.
- Spacing/layout: original map, tab geometry, mode grouping, header, story note,
  framing and footer proportions retained. Uniform scale; no crop or overflow.
- Colors/tokens: original olive metal, cream paper, orange accents and shadows
  retained. Native feedback overlays appear only during press/focus/disabled states.
- Images/assets: the original logo, chevrons, mode silhouettes, photos, paper
  edges, hardware, map and cup remain in their original composition. Only normal
  Android bitmap scaling/interpolation is visible after density normalization.
- Copy: approved Home copy retained. Settings and Exit are present. Play Games
  remains reachable through Settings rather than adding a new plate to Home.

No actionable P0/P1/P2 mismatch remains in the scoped Home default state.
Expected viewport adaptation: black aspect-ratio margins, asymmetric where the
device display cutout requires safe space. The reference has no pressed/focused
states; the native touch layer supplies amber ripple/focus feedback.

## Interaction evidence and limits

`qa/home-faithful-09986/checks.json` records Campaign, Quick Game, FFA, Towers,
Maze Escort, Multiplayer, Guide, Hub and About opening and returning with Back;
Settings/Play Games return; updates dialog reports installed 0.99.86; Exit/reopen;
two landscape sizes and restoration of the original override. Actual route
screenshots were inspected. The installed version was 95000186 / 0.99.86.
The crash buffer contained no entries since delivery installation.

Test duration: 550.24 seconds including baseline, bounded by the requested 600
seconds. Only emulator-5562 used. No gameplay, purchases, downloads or music
preference changes were performed. No prepared or seeded gameplay fixtures.

Fixture failures were separate from product results: the Settings assertion
expected mixed-case text while Android renders PLAY GAMES; a one-Tab assertion
missed existing background/container focus targets. These were diagnosed from
actual XML/screenshots. Native button focus was subsequently observed on
Multiplayer (`home-keyboard-focus-button-verified.png`); no game was activated.

## Follow-up polish / constraints

- P3: keyboard traversal visits existing parent/background targets before the
  Home buttons. Keyboard focus containment can be tightened separately.
- Artwork lettering does not independently reflow or enlarge with Android font
  size. The fixed composition is an explicit constraint of this visual test.
- Settings uses a standard native dialog; no Settings design reference was supplied.
- Other screens retain 0.99.85 and are not signed off for fidelity. Gameplay and
  the previously reported dark terrain were outside this Home-only check.

Implementation checklist: selected artwork retained; baseline reproduced; native
targets aligned; real device captures compared at full/detail scale; scoped routes
verified on exact signed APK; original viewport restored; package without publication.

final result: passed
