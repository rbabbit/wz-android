# Responsive Home only

User accepted .86's appearance, then reported black side margins and requested
dynamic phone/tablet Home. Reproduced .86 on owned emulator-5562 before changes;
see before-home.png/XML and original-profile.json. Prior APK/source retained.

- P1: .86 fits a single fixed 1672x941 image into the safe viewport, leaving bars.
- P1: shrinking all controls together cannot keep compact phone touch targets usable.
- Separate full-bleed background, original logo/header/tabs, five mode cards,
  original Project note and footer sprites. Preserve lettering and silhouettes.
- Full-bleed desk + native safe-area content; no stretched lettering or image-wide fit.
- Compact landscape phone: two-column mode grid, two-row utility footer, 48dp
  minimum touch height, Project story reachable by native body scroll.
- Wider landscape phones/tablets: three/two mode arrangement, single-row footer,
  larger individual art and separated Project note. Keep all controls in safe bounds.
- Check wide phone, compact phone, 4:3 tablet and 16:10 tablet; no gameplay launches.
- Exact signed APK: Home destinations and Back, footer, compact scroll, viewport
  restoration. Cap all emulator checks, including baseline, at 600 seconds total.
- Do not change other page designs, publish or disturb retained states/releases.
