# Responsive Home QA — 0.99.87

Scope: Home only, in landscape phone/tablet configurations, and its navigation
returns. Other screens are unchanged and are not approved by this QA result.

Source visual truth: `C:/Users/punke/Documents/ChatGPT Image 25 Nov 2026, 13_35_58.png`,
1672x941 pixels; immutable source atlas `app/src/main/res/drawable-nodpi/home_approved_artwork.png`.
User accepted .86's appearance, then explicitly requested a dynamic, full-screen
Home for smaller phones and tablets. Its new responsive arrangements are expected
adaptations; fixed original image coordinates are not the new layout requirement.

## Actual app evidence

All files below are under `qa/home-responsive-09987/`:

| State | Capture | Pixels | Density |
|---|---|---|---|
| Wide phone / initial Home | home-wide-phone.png | 2400x1080 | 320dpi / 2x |
| Compact phone / initial Home | home-compact-phone.png | 1280x720 | 320dpi / 2x |
| Compact / story scrolled | compact-project-story.png | 1280x720 | 320dpi / 2x |
| Tablet 4:3 landscape | home-tablet-4x3.png | 2048x1536 | 240dpi / 1.5x |
| Tablet 16:10 landscape | home-tablet-16x10.png | 2560x1600 | 240dpi / 1.5x |
| Exact delivery / reopened | home-delivery-final.png | 2400x1080 | 320dpi / 2x |

Native Android UI, not a browser; CSS dimensions/deviceScaleFactor are not
applicable. Viewport labels above describe physical screenshot pixels, not dp.

Full comparison, source and app captures together: `comparison-responsive-full.png`.
Focused original artwork/native controls together: `comparison-responsive-details.png`.
Opened both comparisons and inspected default/compact/tablet captures. Screenshots
are kept at their actual pixel dimensions; comparison sheets fit each whole image
proportionally and label the different viewports. The focused comparison isolates
real native control bounds, preserving art aspect ratio rather than stretching it
to match a different crop. Underlying scene behind masked edges can differ.

## Findings and changes

Baseline `before-home.png`/XML reproduces .86's black side margins. P1: one fixed
image could only shrink with the viewport, giving margins and smaller touch areas.
The pre-edit list is in `issue-checklist.md`; source fallback is `pre-responsive-home.zip`.

Fix: a full-bleed cleaned desk/map background, separate original raster elements,
and a native layout in dp. The same source lettering, silhouettes, logo and paper
materials are drawn independently. Utility footer stays visible; body can scroll
when the Project note does not fit after the five main choices. Main choices and
Single Player/Multiplayer remain initially visible in the tested compact viewport.

Geometry checks first found clipping on short landscapes; compact spacing and
height-constrained card/tab sizes were fixed before installing the candidate.
The final geometry guard checked 1,161 phone/tablet dp sizes for control bounds,
48dp target heights, non-overlapping modes/story and story reachability. This is
supplemental evidence, not a substitute for the actual emulator checks below.

Post-fix required fidelity surfaces:

- Typography: original condensed lettering, utility mixed case, story typewriter
  copy and line breaks remain in the bitmap sprites. No substitute font or second
  visible native label. Controls resize independently, preserving their art ratios.
- Layout: backdrop fills full screenshots; compact two-column modes/two-row footer,
  wide/tablet three/two modes and single-row footer. Content stays inside cutout-safe
  bounds. Native target dimensions are measured from real XML; all thirteen Home
  controls are visible initially, non-overlapping and at least 48dp in tested sizes.
- Colors: olive metal, original cream/orange paper and original selected orange
  Single Player tab retained. Scene crop varies to cover each screen shape.
- Assets: original brand, icons, arrows, hardware, paper and Project note retained
  as individually masked raster regions. Only the old UI was removed from the
  generated background. No replacement icon drawings, fonts or placeholder assets.
- Copy: all original Home labels/story retained; Settings/Exit present; Play Games
  remains in Settings from the prior build. Compact story is reachable by scrolling.

No actionable P0/P1/P2 remains in the tested landscape Home states. This result
does not claim unchanged absolute coordinates or a single image-wide 1:1 scale;
the user explicitly requested responsive reflow and full-screen coverage.

## Functional and fixture checks

`checks.json` records all nine main Home routes and Back on the exact signed APK,
compact Maze/Settings and story scroll, tablet Towers/Campaign/updates, Exit/reopen,
and restoring the original phone size/density. No new crash-buffer entries since
installation. Final APK is a byte-identical copy of the tested candidate; RUNTIME.json
records its hash and unchanged content-asset metadata comparison against .86.

Initial tablet profile changes left the headless display in sensor portrait, with
a landscape app letterboxed by Android. These captures were not accepted as tablet
layout results. Inspecting window/native state identified a fixture orientation
issue; locking the virtual display to landscape produced full 2048x1536 and
2560x1600 captures. No manifest/orientation policy was changed. Original 1080x2400
override, 320dpi and free/0 user rotation were restored before delivery checks.

**Timing requirement failed:** continuous emulator check window plus baseline was
614.00 seconds, exceeding the requested ten-minute maximum by 14 seconds. The
reserve-time guard stopped normal checks; the final reopen capture/timing closure
still overran. This is explicitly disclosed, not converted into a passed cap check.
No emulator calls followed the final capture. All work used only emulator-5562.
No saved states were deleted/seeded; no games, downloads or purchases were started.

## P3 polish and scope limits

- Mask edges/shadow fringes around standalone paper/metal pieces can be refined.
  Their lettering and paper artwork remain original; there is no visible text clipping.
- The separate footer rail can show a stronger join with the cover-cropped scene,
  especially on a tablet. Scene decorations crop differently at each aspect ratio.
- Android font enlargement/localisation does not independently reflow bitmap labels.
- Tablet checks are landscape emulations on the owned phone emulator. Physical
  tablets, portrait app layout, foldables/multiwindow and gameplay were not tested.

Checklist: baseline reproduced; original sprites retained; full-bleed responsive
Home implemented; phone/tablet snapshots and native target bounds inspected;
navigation checked on exact signed bytes; original profile restored; previous
APKs/source preserved; source and delivery packaged without publication.

final result: passed

The final result above is **scoped visual/interaction QA only**. Budget compliance
failed as stated above, and the other pages remain outside this sign-off.
