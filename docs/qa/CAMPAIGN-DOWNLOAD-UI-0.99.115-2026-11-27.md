# Command Wheel default and Campaign download header — 0.99.115

Documentation-only GitHub memory. App implementation and APK/source artifacts remain local user-test deliveries. No app-code/APK/feed/Play publication is authorized by this record.

## Report and cause

The user requested Command Wheel as the default in-game UI, visible Campaign video-download progress, the exact instruction “Please Download Video first to Play” beside the top download control, and removal of both the instruction and download control once videos are ready.

`InGameUiSettings.commandWheel()` used `original` as the preference fallback. It now uses `command-wheel`; an explicit saved Original UI choice is preserved. This shared setting supplies the existing single-player and multiplayer bindings. The choice dialog and manual switching remain available.

The download backend already publishes received-byte updates about every 120 ms. `CampaignSetupView.update()` already computed a percentage and progress bar, but both were appended at the **bottom of the long Project dossier**, inside its scroll view. The top button remained unchanged, so there was no visible progress where the user was looking. Pre-fix diagnosis on the installed 0.99.114 APK used an explicitly disclosed external 50% view render: status and progress existed but their global visible rectangles were empty. That diagnostic did not represent a real download. Delivery verification uses the real pinned archive.

## Repair

The Campaign toolbar now contains the download/cancel control, a visible amber progress bar beneath it, and the requested instruction beside it. During transfer the same visible status shows percentage and received/total MB. Checking, verification and installation have indeterminate phase status. Pause/failure text remains in this header so recovery information is visible.

The complete header, message, download control and progress bar are hidden when `CampaignVideoStore.ready()` becomes true. New Campaign and Continue use their existing readiness gates. `WarTableScene.PageBody` now excludes a GONE toolbar from its measured top space, so completed downloads do not leave an empty header-sized gap. The Project copy, narration, media validation, hashes, pause/resume transport and gameplay are retained.

Modified product sources: `InGameUiSettings.java`, `CampaignSetupView.java`, one toolbar-visibility measurement condition in `WarTableScene.java`, and version metadata. Native engines and assets are retained from tested 0.99.114; no native rebuild is required for this UI repair.

## Fixture and observer discipline

Reuse owned emulator5562 only. Before testing missing-media behavior, the external instrumentation atomically renamed the original installed movie directory to `sequences-v1.qa115-preserved`, without deleting saves or original media. The exact delivery APK performs its normal real HTTPS download, hash validation and video installation. The emulator transfer is temporarily limited to 16 Mbps to make progress and pause states observable; restore full speed when finished. After testing, restore the original media directory and preference and retain the newly downloaded directory separately. No game progress or units are seeded.

The helper is external instrumentation and is excluded from the delivery APK. It reads private native view/store state; its two explicit fixture operations preserve and restore media. The pre-fix 50% render is a diagnostic only. For preference clicks, wait until the expected saved value is observable: ADB input injection can return before the UI callback runs. An initial observer-race failure is retained separately; the next native read showed that the choice was already saved. Do not change product code to repair that helper timing.

The ready test environment has limited staging space for a second near-1-GB APK. Preserve the installed data using `pm uninstall -k`, then install the exact new APK; never uninstall without `-k` or disturb 5558/5560. Preserve previous APK and complete-source fallbacks.

## Required focused checks

Verify the exact installed APK hash, unset-preference default and actual checked dialog option, saved Original UI choice and switching back, missing-media instruction/readiness gates, actual growing transfer bytes/percentage/bar, compact and wide layout, verified installation removing the entire header, clean Campaign return, and restored prepared media. Inspect actual screenshots. Do not infer download progress from static DOM/text or from the synthetic pre-fix render. Re-test pause/resume transport when that backend is changed; it was retained for this layout/default repair.

This task starts 18:49:42 UTC on 27 November 2026; the retained maximum one-hour ceiling is 19:49:42 UTC including setup/recovery. It is a ceiling, not a target. Stop immediately after the relevant checks pass. No full Campaign mission, native gameplay regression, multiplayer journey or long production suite is needed for these unchanged paths. Exact results and artifact hashes are recorded with the frozen delivery.

## Completed checks and limits

Runtime checks and actual screenshot inspection stopped at **18:59:17 UTC**, well before the ceiling. The app/observer was stopped after the fixture was restored. The exact installed APK hash, individual passing checks and screenshots are retained in `work/campaign-download-115/`.

- With `style` unset, the exact APK returned Command Wheel and the real dialog showed it checked. Choosing Original UI persisted on reopening, and choosing Command Wheel worked.
- Before media installation, the instruction and download button were visible at the top, with New Campaign and Continue disabled.
- The normal pinned 215,283,360-byte HTTPS transfer ran once. Native byte counts increased; the actual wide screenshot shows **27% (56.8 / 205.3 MB)** with the visible amber bar and instruction. The normal archive verification and installation completed, readiness became true and both footer actions enabled.
- The instruction, download button and bar all disappeared after installation, with no empty toolbar space. Wide and compact Campaign returns stayed clean.
- The compact **50% progress screenshot is an explicitly diagnostic view render** on the same exact APK, not a second network transfer. The original prepared movies, UI preference, full emulator network speed and wide viewport were restored. The newly downloaded movies were retained separately.

Android's UIAutomator tree returned cached old button text during transfer even while the screenshot and native view showed CANCEL DOWNLOAD. A planned label-based pause tap therefore did not occur. By the next inspection the real download had completed successfully. The transfer was not repeated merely to satisfy that helper step. Use current native view bounds for rapidly changing controls; do not mistake stale accessibility text for a product failure. Pause/resume, failure recovery and every intermediate verification/installing screen are **not newly certified** by this focused run; their unchanged backend was preserved. Failed helper attempts and the timing diagnosis are retained separately from the passing delivery checks.


## Frozen delivery hashes

- APK: `Warzone-2100-Android-0.99.115-Campaign-Download-UI-Test.apk`; SHA-256 `9f6787e3f1ef3354fd7ffd52069160b1254d15448a2d48a1e562e889d5a2dffe`.
- Complete matching source: `Warzone-2100-Android-0.99.115-Campaign-Download-UI-Source.zip`; SHA-256 `eacedaaf888b30c96d0acdb10d350299a524cce22e03e6c19aea04f13aa7bc9a`; 3,405,385,607 bytes.
- All product asset sizes and CRCs match 0.99.114, including native engines and media. Android's generated `assets/dexopt/baseline.prof` changes with the new Java DEX and is excluded from the product-asset comparison.
- Normal demo-ad build and retained signing identity passed. Exact APK installed/checked, complete-source overlay verified. These are local preserved artifacts; only documentation was uploaded.
