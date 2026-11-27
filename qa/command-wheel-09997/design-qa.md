# Command Wheel visual QA

Approved source: selected-05.png and 01–16 open-state images in approved-mocks. Actual emulator captures are alongside this report. The supplied menu.png and older sepia menu sketches are not the implementation reference.

## Reference comparison

The selected mock uses a slim black header, white condensed lettering, amber accents, six-sector lower-left wheel, centre close target, attached two-column Units tray, native battlefield and lower power strip. The implementation retains those anchors. On the 2400×1080 capture normalized to 1400×630, the wheel occupies about 22% of width and the attached Units panel about 21%, close to the reference proportions. Native minimap shape and bundled game artwork are retained rather than replacing the running battlefield with the mock. Build, Research, Manufacturing, Designer, Blueprints, Orders, Players, Intelligence, Music and Help use the shared dark panel treatment and actual existing content/handlers.

Quick Game and Maze retain their mode-specific wave/convoy status and controls. Their six sectors expose existing mode actions. They do not expose fabricated research or production actions. Original UI receives no wheel stylesheet/data flag.

## Issues found and disposition

- Fixed: square selected-wedge background; duplicated old power display and legacy dock; initial settings list contrast; preference cached until Activity restart; isolated Help iframe retaining the sepia guide skin.
- Fixed: Quick Game/Maze defence picker inherited static/centred geometry, overlapped the header and retained its old circle decoration. Candidate 6 sets fixed panel bounds, resets transforms, removes the old decoration and hides the picker while the wheel is open.
- Fixed in QA fixture: Android accessibility bounds do not reliably account for scaled WebView coordinates. Final mode/layout touch checks calculate rendered DOM button positions and issue actual ADB taps. No synthetic production completion or progression was seeded.
- P3 retained: the existing lower-left transient mode hint can run partly behind the wheel launcher. The full defence/instruction text remains available in its panel. No clipping of the wheel or primary mode controls was observed in the captured phone/tablet states.
- Existing engine limitation: terrain is unusually dark in this owned emulator, including the baseline Original UI. This work does not claim to resolve the renderer issue.
- Existing Help catalogue image links can show missing illustrations. Guide navigation/content remains available; this task only isolates its Command Wheel styling.

## Scope limits

This is a functional implementation using native game content. It does not add the mock's invented 3D designer preview, custom minimap frame, formations or new simulation commands. Live multiplayer, long campaign runs and destructive demolition completion are not established by these focused checks. See VERIFICATION.md for exact APK evidence and check boundaries.
