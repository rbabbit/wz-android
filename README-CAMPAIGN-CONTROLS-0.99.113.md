# Campaign Build controls — 0.99.113

Local normal-channel test APK with demo ads and retained signing identity, version code 95_000_213. No publication, VPS/feed, AAB, GitHub app-code push or Google Play operation.

## Reproduced cause of the control error

The user confirmed that Build produced the reported message. The exact error was reproduced on the retained 0.99.112 APK with All Combat ON:

1. Open the command wheel and Build.
2. Close Build using its panel control.
3. Open the wheel and choose Build again, without visiting another command page.
4. The catalogue remains closed, the wheel reports `accepted:false`, and the exact message "The control did not open. Please try again." appears.

The problem was a stale completed request, rather than a missing constructor or insufficient power. `toggle('build')` stored `state.headerRequest`. `open('build')` discarded the Promise returned by `openSidebar()`, so completion never cleared that request. Closing Build uses `selectMode()`; its generic `close()` returns immediately when there is no full command page, leaving the Build request intact. On the next tap, `samePending` evaluates true and the toggle takes the **close** branch instead of opening Build. The wheel's existing 2.5-second state check then accurately finds no open catalogue and emits the error.

The repair returns the existing `openSidebar()` Promise and clears only that same Build request when it settles. Request identity protects a newer action from an older completion. In-flight cancellation and the existing visible-panel toggle semantics remain in place. Native selection, construction validation, costs, orders and queues remain authoritative.

See `work/campaign-controls-113/REPRODUCED-build-reopen.json`, `REPRODUCED-toast-visible.png` and `BUILD-ERROR-CAUSE.json`. Early diagnostic passes through Research or Manufacturing did not reproduce the problem because closing those full pages cleared the stale request; the direct Build-close-Build sequence is the necessary regression.

## Other repairs

- Selected Build rows now receive their amber surface and light name/cost text together. Scoped layered rules override the old transparent-row background and dark selected-ink collision. Normal unselected rows and Original UI retain their existing styling.
- The Project Command Center now uses its original engine-rendered thumbnail instead of the footprint fallback. The source is native BuildController card index 1 in the retained `qa/v5.5/stock-build-menu.png`. Extraction uses the same coordinates/formula as `tools/extract-build-thumbnails.py`; the source rectangle and output are recorded in `hq-art-provenance.json`. No generated game artwork was substituted. Only the `A0CommandCentre` image mapping changes; catalogue costs, footprints, build points and other gameplay fields compare identically against 0.99.112.
- Any future rejected wheel action now identifies the action in its message and `lastResult.reason`. A successful action hides a preceding wheel notice so an old error does not linger over the new screen. The existing timeout was not increased to disguise the failure.

## Verification and limits

The exact installed APK hash, passing checks, budget and timestamps are in `work/campaign-controls-113/VERIFICATION.json` and `checks.jsonl`. Runtime work uses owned emulator5562, its retained temporary userdata and the normal Campaign checkpoint. No units, buildings or progress were seeded. The original retained 5558/5560 data, earlier saves and previous APK/source deliveries remain preserved.

The focused checks cover All Combat ON; consecutive Build close/reopen cycles without intervening pages; completed request cleanup; selected Generator name/cost contrast; loaded native HQ artwork; native constructor IDs; return to native All Combat selection; Research/Manufacturing transitions; and compact/wide layout and restored wheel input. Exact details and any limitations are recorded in the verification file rather than inferred from successful compilation.

No complete mission or long production suite is part of this repair. Original UI's visual journey and other mode gameplay are not represented as newly tested. The shared original Build toggle handler is retained; the change repairs its completed-request lifecycle.

The maximum one-hour allowance starts 17:35:18 UTC on 27 November 2026 and ends 18:35:18 UTC, including setup and recovery. It is a ceiling, not a target. Stop testing when the relevant checks finish.

## Fixture lessons

Use the documented geometry-aware `tap_panel()` helper for real physical taps after viewport changes; UIAutomator can expose zero-size entries. Close a native-mirrored panel explicitly before opening the wheel in automation if the panel intercepts the shortcut; do not mistake a helper's missed tap for the reported Build error. Serialize device-driving scripts. Native startup readiness, actual screenshots and native selection reports are required evidence; scripts or populated DOM alone do not establish a visible screen.

The complete source package overlays the scoped repairs and curated evidence onto the verified complete 0.99.112 source archive. Private keys, credentials, raw userdata and compiled diagnostic/APK artifacts are excluded from the new overlay.
