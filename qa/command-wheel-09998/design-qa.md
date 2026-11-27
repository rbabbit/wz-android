# Command Wheel visual QA 0.99.98

Visual target: approved-small-header.png, the last approved original amber mock with the small cover-style title. Rejected monochrome explorations are excluded. Reference is1672×941; phone captures are2400×1080, compact1280×720, tablet2048×1536. reference-delivery-comparison.jpg normalizes phone density to1672 wide and labels the different viewport ratios. The comparison uses the matching Units-open state from wheel-1; its header, Units layout and radar art are unchanged in delivery. Native map, unit count and camera content differ from the mock and are intentionally live data. Final candidate3 mode reports are also inspected.

## Findings and fixes

- P1 fixed: Intelligence inherited translateX(-50%) while left was14px. Baseline x=-386 clipped history, heading and text. Corrected left14/transformnone keeps it inside the viewport.
- P1 fixed: the optional skin's opaque panel backdrop covered the native model aperture. The panel stays transparent; its existing clipped ::before supplies the dark surface around the real native preview.
- P2 fixed: selected report descendants inherited dark ink on dark amber. Explicit light text restores contrast.
- P2 fixed: defence reports overlapped the Quick Game/Maze status row. Candidate3 places these panels at102CSSpx and reserves their height below that row.
- P2 fixed: missing right-side map bezel/compass. Generated transparent frame art follows the real native radar bounds; its content and aspect ratio are not stretched. Pointer events pass through to the existing radar handler.
- P3 retained: the native minimap's original viewport polygon/north mark can remain inside/near the new decorative bezel. These are live engine information, not replaced with mock data.
- Existing emulator renderer limitation: terrain is unusually dark, also in the pre-edit baseline. This task does not change the engine renderer or game art.

## Required fidelity surfaces

- Typography: small cream cover-style bitmap heading, no orange header rule; original condensed UI type retained elsewhere. Header text is readable and subordinate to game controls. The bitmap recreates the supplied lettering; no claim is made that a licensed original font file was identified.
- Layout: header, wheel and panel anchors retained; native map aspect preserved. Intelligence search/list/detail and close control remain on-screen on phone and tablet. Resize captures are judged only after native preview frames advance; early screenshots during viewport handoff showed transient content and are retained as evidence, not passed states.
- Colour: original charcoal, white/cream and amber palette retained. No monochrome redesign. Selected report text has restored contrast.
- Images: actual native units, map and rotating Intelligence model retained. Header/bezel/compass are generated raster assets with transparency; no handcrafted replacement map or model is used.
- Copy: exact heading Strategy by Design - Warzone 2100; existing native report descriptions and mode status preserved. No fabricated stat bonuses or research history.

Final candidate3 Maze and Quick Game screenshots show the corrected report origin below the live status row, native model and description, and close/return paths. No remaining P0/P1/P2 issue was observed in the checked scope.

final result: passed
