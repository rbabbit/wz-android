# Rewards art and footer feedback — 2026-11-27

## Request and reproduced cause

The user approved the clean rendered Defences mock and authorized replacement of the enlarged blurry Rewards images plus feedback on shared footer actions. They requested limited testing because more work remains. Original user screenshots and native code were inspected before edits; the issue checklist is retained in `work/rewards-feedback-119/AUDIT.md`.

Standard Rewards icons were 60×46 GIFs enlarged into previews. More Fortress already had 529–534 pixel native renders. Footer actions had functioning callbacks, but lacked consistent immediate sound, pressed feedback and launch acknowledgement before busy callbacks.

## Implementation

Version 0.99.119 / 95000219. Four new transparent PNG atlases provide 512 or 627 pixel item regions. `RewardArt` decodes one region per item; `RewardsView` retains its existing item cache and uses the same image in thumbnails and selected preview. Existing high-resolution More Fortress renders remain, with generated sensor/concrete aliases. All 32 catalogue entries were loaded successfully at runtime with a minimum 512 pixel region. Artwork is illustrative; native structure models and item effects are unchanged. Provenance/grid checks are in `art-generation.json`.

`FooterActionFeedback` is installed on the shared `WarTableScene` footer buttons and embedded Crystal Skirmish footer. Existing enabled states, callbacks, navigation and hit targets are retained. Touch-down adds immediate tint and a small depression. Accepted activations use a locally synthesized 38ms mechanical click, brief action-specific status text and a 650ms repeat guard. Two animation callbacks allow feedback to paint before the original callback. Disabled/cancelled gestures stay silent, and keyboard/accessibility activation uses the same path. Text measurement keeps the original label width while pending. Sound respects Android ringer/system-volume/touch-sound settings; no new preference is added.

No Save action was added to Crystal Skirmish. All previous assets, including native engine files, match 0.99.118 byte-for-byte by packaged CRC and size; the only new assets are the four Rewards atlases. The new packaged WAV and PNG bytes match source. See `integrity.json`.

## Exact APK evidence

Installed APK SHA-256: `e8ff5e46bb80fdf1b0137f2d3250826c05a6f56b9b47c9c0d7cadcb025f0c6b5`.

Owned headless emulator5562 only. Storage recovery used package uninstall with `-k` and retained existing data; prior APK/source fallbacks remain. No units, progression, currency, purchases or ad eligibility were seeded for this pass. Wallet 360 was already present from the preceding build's gameplay. External observer/helper code is retained separately and is not bundled in the app.

Passing focused checks in `checks.jsonl`:

- Immediate pressed tint/depression before callback; saved native screenshot.
- One accepted sound stream and one callback under rapid repeat, with the repeat suppressed.
- Native draw observer saw acknowledgement before the original callback.
- Label and pressed state restored; disabled and cancelled gestures blocked and silent.
- Android touch sounds disabled: action still works, sound remains silent; original setting restored.
- Physical keyboard Enter and accessibility click each invoke once.
- Defences, Artillery, Support and Fortresses native screenshots reviewed; compact Defences reviewed at 1280×720, then viewport restored to 2400×1080.
- All 32 catalogue images load at full resolution; Rewards Back restores Towers controls.
- Real Towers Play launches its native battlefield once, followed by successful normal Return and restored controls.
- Real Quick Game Play Level 1 launches its native battlefield once.

The feedback component fixture creates the real shared footer Button with a counted callback, then removes it. It verifies feedback behavior without launching another game or changing progression. Real launch checks are separately identified. SoundPool stream creation and mute behavior were observed; host emulator audio was muted, so subjective speaker quality/loudness remains for the user.

## Limits and stopping point

Quick Game's first Back did not show the expected Return dialog within the bounded wait. Inspection still showed an active Quick game, with no startup failure. The attempted follow-up did not complete before the QA helper deadline; the app was force-stopped and testing ended. Quick Game return is therefore explicitly unverified, rather than reported as passing or diagnosed as a new product bug. Raw launch log and observed screen are retained. No further launch or long recovery loop was run.

No full-mode gameplay, production, movement, saved-game reload, purchases, Satellite effects, ad networks or all-map playthroughs were repeated. Footer coverage on other modes follows their shared source implementation, not newly observed individual launch journeys. The scoped screenshot review is in `work/rewards-feedback-119/design-qa.md`. This is a local user-test delivery only; no APK, app code, update feed, VPS or Play publication is authorized.
