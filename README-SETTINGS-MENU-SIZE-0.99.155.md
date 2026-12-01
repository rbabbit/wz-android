# Full-screen Settings and menu pictures — local test0.99.155

The old fixed-width Settings dialog used stock white buttons and outline-only choices. It now uses the approved nearly full-screen parchment layout: aligned labels and controls, filled amber selections, a labelled Music switch, a plain Close control, and stacked Play Games/Supporter Pack rows. Small screens scroll, with a persistent narrow indicator and at least44dp interface/unit selection targets.

Menu item size is a separate saved1–10 preference. Level1 uses the original56px thumbnail scale at a normal viewport,5 retains the approved large two-by-two catalogue, and10 shows the largest full-height cards. Intermediate sizes interpolate against the current available space;8–10 use one column. This setting changes actual card/image layout bounds and corresponding touch targets. It does not change world units, structure footprints, native statistics or multiplayer rules. Unit visual size remains its separate1×–5× setting.

The shared Build catalogue and Quick Game/Maze picker read the same Android preference, including the multiplayer activity. All existing shared game launch pages include the size service. These are the enlarged Command Wheel Build cards; this does not redesign the legacy Original UI or unrelated Research/Manufacturing screens.

Two drag problems were reproduced during testing. Native catalogue gaps missed the native scroll target; the whole visible catalogue now participates. Maze's full-height browser card received touch events without scrolling; the tiered picker now handles pointer dragging, the final release position and momentum directly, suppressing selection/Info clicks after a drag. Quick/Maze keep their existing browser-painted previews and native rules.

The signed APK keeps the154 game engines, map/media assets, structure-clearance changes and all nine external data-cache payloads. Existing APKs, source archives, saves and owned test states are retained. Only owned emulator5562 and an unlisted private desktop4.7 multiplayer host are used. No VPS/feed, GitHub, SourceForge or Google Play publication is authorized or performed.

## Verification evidence

The exact delivery candidate and per-check results are recorded in `work/settings-menu-size-155/VERIFICATION.json`. `APK-SOURCE-MATCH.json` verifies packaged UI files, all unchanged native engines and the cache manifest. `FINAL-LINEAGE.json` shows that the final tier-scroll update leaves the Java DEX, Settings, common Build sizing and native game engines identical to r7; only the tier-picker pointer handler differs. The initial fallback is the retained154 r3 APK and verified complete source.

All ten native slider steps, saved reopen values, interface/unit selections, Music tapping/persistence and both account destinations passed during development. Final-candidate evidence includes compact/wide Settings, real native preference reads, picture visibility and geometry, physical scroll/selection, correct per-card Info and repeated close/reopen. A real PillBox1 order used existing native constructor IDs and reached completion; no units or progression were seeded. Prototype-only diagnostic results are labelled and are not delivery-APK passes.

Full missions, later waves, purchases/sign-in, audible emulator output, public multiplayer/network-family regression and every legacy Original UI journey are outside this focused verification. Other shared modes reuse the same verified assets; source parity does not claim every mode was played again.

**MP limitation:** The exact APK displayed real MP pictures in2×2, fitted the viewport and scrolled successfully. The private desktop4.7 session then ended with game-time CRC synchronization errors before selection/return checks. A controlled1× world-size run also disconnected with Build closed and zero menu previews rendered. This reproduces the connection/synchronization problem independently of card dragging; its underlying cause is unproven. MP selection, direct reopening and return-to-battle verification remain incomplete. Do not describe MP or the whole app as fully tested.

Complete matching source is overlaid onto the preserved verified154 archive. Private signing inputs are excluded. Source CRC/hash verification is recorded separately after packaging.
