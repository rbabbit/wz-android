# Campaign Build error diagnosis and fixes — 0.99.113

> **Artwork correction, 0.99.114:** The 0.99.113 pyramid thumbnail was misidentified. It depicts the Command Relay Center (`A0ComDroidControl`, `bldrdcm0.pie`), not the Command Center HQ (`A0CommandCentre`, `blhq.pie`). Loading and screenshot checks proved that the image displayed, but did not establish its identity. Use the official 4.7.0 `doc/images/hq.png` for HQ; SHA-256 `7f5fc56bf8a713828825a3c60d33b19b3f7764341197c7ffeb587efe7419f4ba`. Verify structure IDs and official artwork, never infer identity from a grid position. The Build request and selected-row diagnosis below remain valid. See the 0.99.114 correction record for the replacement and steering regression.

> Saved to GitHub as documentation only on 27 November 2026. The app implementation, APK and complete source archive described below remain local test deliveries; this documentation commit does not publish them. Evidence paths refer to the retained local checkout or its complete source archive, not additional files uploaded by this commit.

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
- **Superseded artwork change:** 0.99.113 replaced the footprint with an extracted native card, but selected the relay-centre image incorrectly. The extraction record describes what was shipped, not proof of HQ identity. Only the image mapping changed; catalogue costs, footprints, build points and other gameplay fields remained identical to 0.99.112. The correct original HQ art is documented above.
- Any future rejected wheel action now identifies the action in its message and `lastResult.reason`. A successful action hides a preceding wheel notice so an old error does not linger over the new screen. The existing timeout was not increased to disguise the failure.

## Verification and limits

The exact installed APK hash, passing checks, budget and timestamps are in `work/campaign-controls-113/VERIFICATION.json` and `checks.jsonl`. Runtime work uses owned emulator5562, its retained temporary userdata and the normal Campaign checkpoint. No units, buildings or progress were seeded. The original retained 5558/5560 data, earlier saves and previous APK/source deliveries remain preserved.

The focused checks cover All Combat ON; consecutive Build close/reopen cycles without intervening pages; completed request cleanup; selected Generator name/cost contrast; thumbnail loading (identity later found incorrect); native constructor IDs; return to native All Combat selection; Research/Manufacturing transitions; and compact/wide layout and restored wheel input. Exact details and any limitations are recorded in the verification file rather than inferred from successful compilation.

No complete mission or long production suite is part of this repair. Original UI's visual journey and other mode gameplay are not represented as newly tested. The shared original Build toggle handler is retained; the change repairs its completed-request lifecycle.

The maximum one-hour allowance starts 17:35:18 UTC on 27 November 2026 and ends 18:35:18 UTC, including setup and recovery. It is a ceiling, not a target. Stop testing when the relevant checks finish.

## Fixture lessons

Use the documented geometry-aware `tap_panel()` helper for real physical taps after viewport changes; UIAutomator can expose zero-size entries. Close a native-mirrored panel explicitly before opening the wheel in automation if the panel intercepts the shortcut; do not mistake a helper's missed tap for the reported Build error. Serialize device-driving scripts. Native startup readiness, actual screenshots and native selection reports are required evidence; scripts or populated DOM alone do not establish a visible screen.

The complete source package overlays the scoped repairs and curated evidence onto the verified complete 0.99.112 source archive. Private keys, credentials, raw userdata and compiled diagnostic/APK artifacts are excluded from the new overlay.

## Exact tested delivery and completed checks

- APK: `Warzone-2100-Android-0.99.113-Campaign-Build-Fixes-Test.apk`.
- APK SHA-256: `ed9dc0b05ee5ad9df9f2f6cd5827b3adcae271ac1b22a02fd70ec5e06271b242`.
- Complete source: `Warzone-2100-Android-0.99.113-Campaign-Build-Fixes-Source.zip`.
- Complete source SHA-256: `b8fa207a16da7d21de633be28dbfde00a602b4e090a839cf06e5e020465d1300`.
- The installed APK hash matched the delivered APK. Release compilation, signature identity and package/source integrity passed.
- Tests began at 17:35:18 UTC and stopped at 17:51:47 UTC on 27 November 2026, before the 18:35:18 UTC ceiling. No extra test time was used to fill the allowance.
- Three direct wide-screen Build close/reopen cycles passed with All Combat ON. The completed Build request was null after each open, and every wheel action reported accepted.
- The normal group of three native constructor IDs was retained in Build. After closing, native All Combat selected IDs again matched the commandable combat IDs.
- Research and Manufacturing opened successfully after Build.
- Thumbnail loading (HQ identity was incorrect), selected Generator name/cost colours and actual screenshots passed at 2400 × 1080 and 1280 × 720. Compact Build reopening and restored wheel input passed.
- No full mission, long production suite, new Original UI visual journey or other-mode gameplay pass is claimed.

## Required next-time regression

A single successful Build opening is insufficient. Test **Build → close → Build again directly**, without opening Research or Manufacturing between attempts; those pages previously cleared the stale request and concealed the bug. Inspect the completed request state, actual open catalogue, action acceptance, selected-row contrast and native unit IDs. Reuse the prepared fixture and stop when these focused checks pass. Do not restart renderer investigation or rebuild a unit setup for this regression.
