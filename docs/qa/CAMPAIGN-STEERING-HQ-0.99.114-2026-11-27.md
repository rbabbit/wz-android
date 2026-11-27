# Campaign steering regression and HQ artwork correction — 0.99.114

Documentation-only GitHub memory. App changes and artifacts remain local test deliveries; no APK, app-code, feed, Play or AAB publication is authorized by this record.

## Steering failure and cause

The user reported that dragging the Campaign Army steering pad did not move units. On the exact installed 0.99.113 APK, the four normal combat units were selected and commandable, All Combat was ON, and the native world was safe. Physical pad input wrote new nonces to `/tmp/warzone-mobile-steering.json`, but native orders and positions remained unchanged. This separated native-engine failure from touch or selection failure.

The Android `ArmySteeringPad` sends tilt through `BattleControls` and `native-battle-controls.js`. The JavaScript writes the native steering input file with world-context protection. The existing native consumer is `MobileSteering` in `vendor/native-patrol/source/mobile-steering.h`, called from the native frame after Repair and Patrol. However, the active shared WASM did not contain that consumer.

The installed pre-fix shared WASM SHA-256 was `cd3f48d8e2b10125b8ee6db7f06197dae585d135f8cd6575429b35c02d8c6280`. It exactly matches `vendor/native-099/runtime-integration.json` and that build's retained output. The 0.99.101 notification rebuild linked the older `vendor/native-093` hci/order/keybind objects. Its recipe retained the notification changes but omitted the later steering handler. The old Patrol builder also defaults `STEERING=False`; its explicit `--steering-output` option enables the handler. Rebuilding from an earlier recipe without checking gameplay object lineage can silently remove controls while leaving their UI visible.

## Repair and reproducible build

Recompiled the shared hci/order/keybind adapters with steering enabled. Re-linked using the exact active `vendor/native-099/native-build.json` isolated recipe, replacing only the relevant gameplay adapters and retaining the newer console/notification objects, inherited display/droid/spectator objects, libraries and other settings. Integration retains the active package tables, remote package paths, missing FS directories and output hooks.

`tools/build-native-patrol.py` now accepts `--variants` and `--baseline-build`. To reproduce into a **fresh** output directory under WSL:

```sh
python3 tools/build-native-patrol.py \
  --steering-output vendor/native-steering-FRESH \
  --variants shared \
  --baseline-build vendor/native-099/native-build.json
```

Do not use the older default link recipe or omit the steering option for this delivery. Do not rebuild unrelated engines merely to fill a time allowance. The retained `vendor/native-steering-114/generated`, `raw/shared/steering-build.json` and logs identify the exact generated source and isolated link command. The first diagnostic link was superseded by the retained-baseline link before the APK was built or installed.

Native steering uses normal queued MOVE orders for selected eligible ground combat units, camera-relative direction, path checks, Repair protection, world-context and safety guards, and an input timeout. Release stops the steering-owned move. No screen-click movement workaround or seeded units were added. The shared engine is also used by FFA/Challenge/Duel; their gameplay journeys are outside this focused Campaign check. Towers and multiplayer engines were retained.

## HQ versus Command Relay Center

The 0.99.113 pyramid thumbnail was wrong. It depicts `A0ComDroidControl` (Command Relay Center, `bldrdcm0.pie`), not `A0CommandCentre` (HQ, `blhq.pie`, base `blbhq.pie`, `CCSensor`). The previous extraction/grid-position assumption was incorrect. A loaded image and a visually clean screenshot do not prove identity.

The replacement is the unmodified original [official 4.7.0 HQ image](https://raw.githubusercontent.com/Warzone2100/warzone2100/4.7.0/doc/images/hq.png), verified against the local official source. The [official HQ guide topic](https://raw.githubusercontent.com/Warzone2100/warzone2100/4.7.0/data/base/guidetopics/wz2100/structures/hq.json) explicitly identifies visual stat `A0CommandCentre` as Command Center. Image SHA-256: `7f5fc56bf8a713828825a3c60d33b19b3f7764341197c7ffeb587efe7419f4ba`. Keep the normal catalogue name and native gameplay data; this correction replaces only its image.

The older 0.99.113 GitHub record has an explicit erratum. Its Build request and selected-row diagnosis remain valid. Do not reuse the relay thumbnail for HQ.

## Evidence and workflow

Evidence lives in `work/hq-art-correction-114/`: pre-fix native observation, exact installed APK identity, physical-input samples, native orders/positions, screenshots, build logs, source and delivery manifests. The complete source archive preserves the earlier full source and overlays this repair. Never archive private signing inputs or raw emulator userdata.

Use the existing owned emulator5562 temporary fixture and normal Alpha checkpoint; no seeded units/buildings/progress are needed. Installation initially failed for insufficient storage. `pm uninstall -k` removed only the installed package while retaining saved app data, then the exact APK installed successfully; the checkpoint remained available. Never uninstall without the retained-data option or disturb 5558/5560.

Focused verification must inspect native MOVE orders **while the physical pad is held**, actual changed unit positions, release clearing MOVE, return from Build, and compact/wide screenshots. Do not infer movement from the animated pad or from a new input file. Verify the exact image bytes in the installed APK and visually inspect the correct HQ. Re-run the direct Build → close → Build sequence without intervening pages.

The original one-hour ceiling remains 18:35:18 UTC on 27 November 2026, including setup and recovery. Finish as soon as the relevant checks pass; do not add passing repetitions to consume the allowance. Exact completed results and artifact hashes belong in the delivery section once verification finishes. No full mission, long production or multiplayer pass is claimed.

## Completed focused verification

The exact installed APK SHA-256 is `b06b842ca626fd07c468cc898f6a3dfef287dd3e816273a81bf8e2bf333d8287`. Normal demo-ad release compilation and the retained signing identity passed. Runtime checks and actual screenshot inspection stopped at **18:23:32 UTC**, before the original 18:35:18 ceiling; the app/observer was stopped rather than left running.

- Physical right and left holds on the wide viewport issued native `DORDER_MOVE` (2), changed selected combat units' positions, and cleared MOVE on release.
- After closing Build, physical upward steering issued MOVE, changed positions and stopped on release.
- At 1280 × 720, physical downward steering and rightward steering after another Build return likewise changed native positions and stopped on release. Wide checks used 2400 × 1080.
- Build opened after steering. Direct Build → close → Build passed with no stale request or control error. All Combat selection returned after closing the catalogue.
- The exact installed APK contains the verified official HQ bytes, the image loaded, and actual wide/compact screenshots show the correct HQ tower, legible rows and discreet chevron. The redundant panel Menu button remains removed. The returned battlefield's steering pad and controls stay within the viewport.

No units, buildings or progress were seeded. These are focused Campaign checks, not a full mission or a multiplayer/other-mode gameplay certification. The corresponding complete source and frozen `DELIVERY.json` retain exact archive and artifact hashes.


## Frozen delivery hashes

- APK: `Warzone-2100-Android-0.99.114-Campaign-Steering-HQ-Test.apk`; SHA-256 `b06b842ca626fd07c468cc898f6a3dfef287dd3e816273a81bf8e2bf333d8287`.
- Complete matching source: `Warzone-2100-Android-0.99.114-Campaign-Steering-HQ-Source.zip`; SHA-256 `6b547fac03731e3d7070a2f7efc851b7b7d0cbeb4c4a84529ba03c81fd7b3172`; 3,376,621,340 bytes.
- New shared WASM: `162a2c6f357133ff14aec17996a1c38cf70d7d904fcf0c540b1809f2f1cd6555`.
- Package integrity checks confirmed active asset tables retained, only hci/order/keybind objects and output changed in the active link recipe, exact linked WASM in the tested APK, and Towers/multiplayer engines unchanged.
- These artifact names identify local preserved deliveries. Only this documentation was uploaded to GitHub.
